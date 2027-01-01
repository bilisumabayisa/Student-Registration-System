"""
Enrollment Service Layer
Handles all registration business logic:
  - prerequisite validation
  - co-requisite validation
  - schedule conflict detection
  - capacity enforcement + waitlist promotion
  - hold checks
  - ACID-safe enrollment via select_for_update
"""
from django.db import transaction
from django.utils import timezone

from apps.courses.models import Section
from apps.students.models import StudentProfile
from .models import Enrollment, RegistrationCart, CartItem


class RegistrationError(Exception):
    """Raised when a registration rule is violated."""
    pass


class EnrollmentService:

    @staticmethod
    def _get_completed_course_ids(student: StudentProfile) -> set:
        """Return IDs of courses the student has successfully completed (enrolled/not dropped)."""
        return set(
            Enrollment.objects.filter(
                student=student, status=Enrollment.Status.ENROLLED
            ).values_list('section__course_id', flat=True)
        )

    @staticmethod
    def _get_current_term_enrollments(student: StudentProfile, term_id: int):
        return Enrollment.objects.filter(
            student=student,
            section__term_id=term_id,
            status__in=[Enrollment.Status.ENROLLED, Enrollment.Status.PENDING]
        ).select_related('section')

    @staticmethod
    def validate_prerequisites(student: StudentProfile, section: Section):
        course = section.course
        prereqs = course.prerequisites.all()
        if not prereqs.exists():
            return
        completed = EnrollmentService._get_completed_course_ids(student)
        missing = [p for p in prereqs if p.id not in completed]
        if missing:
            names = ', '.join(f'{p.code} {p.title}' for p in missing)
            raise RegistrationError(
                f'Prerequisite(s) not satisfied for {course.code}: {names}'
            )

    @staticmethod
    def validate_corequisites(student: StudentProfile, section: Section, cart_section_ids: list):
        """
        Co-requisites must either be already enrolled or in the current registration cart.
        cart_section_ids: list of section IDs being registered in the same batch.
        """
        course = section.course
        coreqs = course.corequisites.all()
        if not coreqs.exists():
            return
        completed = EnrollmentService._get_completed_course_ids(student)
        # Courses being registered now (via cart)
        cart_course_ids = set(
            Section.objects.filter(id__in=cart_section_ids).values_list('course_id', flat=True)
        )
        all_satisfying = completed | cart_course_ids
        missing = [c for c in coreqs if c.id not in all_satisfying]
        if missing:
            names = ', '.join(f'{c.code} {c.title}' for c in missing)
            raise RegistrationError(
                f'Co-requisite(s) not met for {course.code}: {names}. '
                f'You must register for them simultaneously.'
            )

    @staticmethod
    def validate_schedule_conflict(student: StudentProfile, section: Section, exclude_section_ids: list = None):
        """Detect time-slot overlaps within the same term."""
        existing = EnrollmentService._get_current_term_enrollments(student, section.term_id)
        if exclude_section_ids:
            existing = existing.exclude(section_id__in=exclude_section_ids)
        for enr in existing:
            s = enr.section
            if s.id == section.id:
                continue
            if s.day_of_week != section.day_of_week:
                continue
            # Check time overlap
            if s.start_time < section.end_time and s.end_time > section.start_time:
                raise RegistrationError(
                    f'Schedule conflict: {section.course.code} ({section.start_time}–{section.end_time}) '
                    f'overlaps with {s.course.code} ({s.start_time}–{s.end_time}) on '
                    f'{section.get_day_of_week_display()}.'
                )

    @staticmethod
    def check_holds(student: StudentProfile):
        active_holds = student.active_holds
        if active_holds.exists():
            hold_names = ', '.join(h.get_hold_type_display() for h in active_holds)
            raise RegistrationError(
                f'Registration blocked due to active hold(s): {hold_names}. '
                f'Please contact the registrar.'
            )

    @staticmethod
    def check_registration_window(section: Section):
        if not section.is_registration_open:
            raise RegistrationError(
                f'Registration for {section.course.code} is not currently open. '
                f'Window: {section.effective_reg_start:%Y-%m-%d %H:%M} – '
                f'{section.effective_reg_end:%Y-%m-%d %H:%M}'
            )

    @classmethod
    @transaction.atomic
    def enroll_student(cls, student: StudentProfile, section: Section,
                       cart_section_ids: list = None, bypass_window: bool = False) -> Enrollment:
        """
        Full enrollment pipeline with all validations.
        Returns the Enrollment instance (status: enrolled or waitlisted).
        Uses select_for_update to prevent race conditions.
        """
        # Re-fetch with lock
        section = Section.objects.select_for_update().get(pk=section.pk)
        student = StudentProfile.objects.select_for_update().get(pk=student.pk)

        # 1. Hold check
        cls.check_holds(student)

        # 2. Registration window
        if not bypass_window:
            cls.check_registration_window(section)

        # 3. Already enrolled?
        existing = Enrollment.objects.filter(student=student, section=section).first()
        if existing:
            if existing.status in (Enrollment.Status.ENROLLED, Enrollment.Status.WAITLISTED):
                raise RegistrationError(f'Already registered for {section.course.code}.')
            # Re-enroll a previously dropped student
            existing.status = Enrollment.Status.ENROLLED if not section.is_full else Enrollment.Status.WAITLISTED
            existing.updated_at = timezone.now()
            existing.save()
            return existing

        # 4. Prerequisites
        cls.validate_prerequisites(student, section)

        # 5. Co-requisites
        cls.validate_corequisites(student, section, cart_section_ids or [])

        # 6. Schedule conflict
        cls.validate_schedule_conflict(student, section)

        # 7. Capacity / waitlist
        if section.is_full:
            position = section.enrollments.filter(status=Enrollment.Status.WAITLISTED).count() + 1
            enr = Enrollment.objects.create(
                student=student, section=section,
                status=Enrollment.Status.WAITLISTED,
                waitlist_position=position,
            )
        else:
            enr = Enrollment.objects.create(
                student=student, section=section,
                status=Enrollment.Status.ENROLLED,
            )
        return enr

    @classmethod
    @transaction.atomic
    def submit_cart(cls, student: StudentProfile) -> list:
        """
        Process all items in the student's cart atomically.
        Returns list of (section, enrollment, error_message) tuples.
        """
        try:
            cart = student.cart
        except RegistrationCart.DoesNotExist:
            raise RegistrationError('No registration cart found.')

        items = list(cart.items.select_related('section__course', 'section__term').all())
        if not items:
            raise RegistrationError('Your cart is empty.')

        cart_section_ids = [item.section_id for item in items]
        results = []

        for item in items:
            try:
                enr = cls.enroll_student(student, item.section, cart_section_ids=cart_section_ids)
                results.append({'section': item.section, 'enrollment': enr, 'error': None})
            except RegistrationError as e:
                results.append({'section': item.section, 'enrollment': None, 'error': str(e)})

        # Clear cart items that succeeded
        successful_section_ids = [r['section'].id for r in results if r['error'] is None]
        CartItem.objects.filter(cart=cart, section_id__in=successful_section_ids).delete()
        return results

    @classmethod
    @transaction.atomic
    def drop_enrollment(cls, enrollment: Enrollment, actor=None) -> Enrollment:
        """Drop a course. Automatically promotes the next waitlisted student."""
        enrollment = Enrollment.objects.select_for_update().get(pk=enrollment.pk)
        if enrollment.status not in (Enrollment.Status.ENROLLED, Enrollment.Status.PENDING):
            raise RegistrationError('Cannot drop: enrollment is not in an active state.')

        enrollment.status = Enrollment.Status.DROPPED
        enrollment.updated_by = actor
        enrollment.save()

        # Promote next waitlisted student
        cls._promote_waitlist(enrollment.section)
        return enrollment

    @classmethod
    @transaction.atomic
    def withdraw_enrollment(cls, enrollment: Enrollment, actor=None) -> Enrollment:
        """Withdraw after the add/drop period."""
        enrollment = Enrollment.objects.select_for_update().get(pk=enrollment.pk)
        enrollment.status = Enrollment.Status.WITHDRAWN
        enrollment.updated_by = actor
        enrollment.save()
        cls._promote_waitlist(enrollment.section)
        return enrollment

    @classmethod
    def _promote_waitlist(cls, section: Section):
        """Move the top waitlisted student to enrolled when a seat opens."""
        if section.is_full:
            return
        next_in_line = Enrollment.objects.filter(
            section=section, status=Enrollment.Status.WAITLISTED
        ).order_by('waitlist_position', 'enrolled_at').first()

        if next_in_line:
            next_in_line.status = Enrollment.Status.ENROLLED
            next_in_line.waitlist_position = None
            next_in_line.save()
            # Renumber remaining waitlist
            remaining = Enrollment.objects.filter(
                section=section, status=Enrollment.Status.WAITLISTED
            ).order_by('waitlist_position', 'enrolled_at')
            for i, enr in enumerate(remaining, start=1):
                enr.waitlist_position = i
                enr.save(update_fields=['waitlist_position'])
            # Fire notification
            from apps.notifications.services import NotificationService
            NotificationService.notify_waitlist_promoted(next_in_line)
