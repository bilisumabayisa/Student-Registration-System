"""
Notification Service – creates in-system notifications and fires emails.
"""
from django.core.mail import send_mail
from django.conf import settings
from .models import Notification


class NotificationService:

    @staticmethod
    def _send(recipient, notif_type, subject, message):
        notif = Notification.objects.create(
            recipient=recipient,
            notif_type=notif_type,
            subject=subject,
            message=message,
        )
        # Attempt email
        try:
            send_mail(
                subject=f'SRS – {subject}',
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=True,
            )
            notif.email_sent = True
            notif.save(update_fields=['email_sent'])
        except Exception:
            pass
        return notif

    @classmethod
    def notify_enrollment(cls, enrollment):
        student = enrollment.student
        section = enrollment.section
        if enrollment.status == 'waitlisted':
            subject = f'Waitlisted: {section.course.code} – {section.course.title}'
            message = (
                f'Dear {student.user.get_full_name()},\n\n'
                f'You have been added to the waitlist for:\n'
                f'  Course: {section.course.code} – {section.course.title}\n'
                f'  Section: {section.section_code}  |  Term: {section.term.name}\n'
                f'  Waitlist Position: #{enrollment.waitlist_position}\n\n'
                f'You will be notified if a seat becomes available.'
            )
        else:
            subject = f'Enrolled: {section.course.code} – {section.course.title}'
            message = (
                f'Dear {student.user.get_full_name()},\n\n'
                f'You have been successfully enrolled in:\n'
                f'  Course: {section.course.code} – {section.course.title}\n'
                f'  Section: {section.section_code}  |  Term: {section.term.name}\n'
                f'  Schedule: {section.get_day_of_week_display()} '
                f'{section.start_time:%H:%M}–{section.end_time:%H:%M}\n'
                f'  Room: {section.classroom or "TBA"}\n\n'
                f'Log in to view your full schedule.'
            )
        cls._send(student.user, Notification.Type.ENROLLMENT, subject, message)

    @classmethod
    def notify_drop(cls, enrollment):
        student = enrollment.student
        section = enrollment.section
        subject = f'Course {enrollment.status.capitalize()}: {section.course.code}'
        message = (
            f'Dear {student.user.get_full_name()},\n\n'
            f'Your registration for {section.course.code} – {section.course.title} '
            f'({section.term.name}) has been {enrollment.status}.\n\n'
            f'If this was not initiated by you, please contact the registrar immediately.'
        )
        cls._send(student.user, Notification.Type.DROP, subject, message)

    @classmethod
    def notify_waitlist_promoted(cls, enrollment):
        student = enrollment.student
        section = enrollment.section
        subject = f'Seat Available: {section.course.code} – {section.course.title}'
        message = (
            f'Dear {student.user.get_full_name()},\n\n'
            f'A seat has become available in {section.course.code} – {section.course.title} '
            f'({section.term.name}). You have been automatically enrolled.\n\n'
            f'Log in to confirm your updated schedule.'
        )
        cls._send(student.user, Notification.Type.WAITLIST, subject, message)

    @classmethod
    def notify_document_reviewed(cls, document):
        student = document.student
        subject = f'Document {document.status.capitalize()}: {document.get_doc_type_display()}'
        message = (
            f'Dear {student.user.get_full_name()},\n\n'
            f'Your uploaded document "{document.get_doc_type_display()}" has been '
            f'reviewed and marked as: {document.status.upper()}.\n'
            f'Notes: {document.notes or "None"}\n\n'
            f'Log in to view details.'
        )
        cls._send(student.user, Notification.Type.DOCUMENT, subject, message)
