"""
Enrollment Views – Cart, Registration, Drop/Withdraw, Schedule, Roster
"""
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404

from apps.accounts.models import User
from apps.courses.models import Section, Term
from apps.students.models import StudentProfile
from .models import Enrollment, RegistrationCart, CartItem
from .services import EnrollmentService, RegistrationError


@login_required
def cart_view(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    active_term = Term.objects.filter(status='active').first()
    cart, _ = RegistrationCart.objects.get_or_create(
        student=profile,
        defaults={'term': active_term}
    )
    items = cart.items.select_related('section__course', 'section__term',
                                      'section__instructor', 'section__classroom')
    return render(request, 'enrollment/cart.html', {
        'cart': cart, 'items': items, 'title': 'Registration Cart'
    })


@login_required
def add_to_cart(request, section_id):
    profile = get_object_or_404(StudentProfile, user=request.user)
    section = get_object_or_404(Section, pk=section_id)
    active_term = Term.objects.filter(status='active').first()
    cart, _ = RegistrationCart.objects.get_or_create(
        student=profile,
        defaults={'term': active_term or section.term}
    )
    if CartItem.objects.filter(cart=cart, section=section).exists():
        messages.warning(request, f'{section.course.code} is already in your cart.')
    else:
        CartItem.objects.create(cart=cart, section=section)
        messages.success(request, f'{section.course.code} added to cart.')
    return redirect('enrollment:cart')


@login_required
def remove_from_cart(request, item_id):
    profile = get_object_or_404(StudentProfile, user=request.user)
    item = get_object_or_404(CartItem, pk=item_id, cart__student=profile)
    code = item.section.course.code
    item.delete()
    messages.info(request, f'{code} removed from cart.')
    return redirect('enrollment:cart')


@login_required
def submit_cart(request):
    if request.method != 'POST':
        return redirect('enrollment:cart')
    profile = get_object_or_404(StudentProfile, user=request.user)
    try:
        results = EnrollmentService.submit_cart(profile)
    except RegistrationError as e:
        messages.error(request, str(e))
        return redirect('enrollment:cart')

    for r in results:
        if r['error']:
            messages.error(request, f'{r["section"].course.code}: {r["error"]}')
        else:
            enr = r['enrollment']
            if enr.status == Enrollment.Status.WAITLISTED:
                messages.warning(request,
                    f'{r["section"].course.code}: Section full – waitlisted (#{enr.waitlist_position}).')
            else:
                messages.success(request, f'{r["section"].course.code}: Enrolled successfully.')
            # fire notification
            try:
                from apps.notifications.services import NotificationService
                NotificationService.notify_enrollment(enr)
            except Exception:
                pass

    return redirect('enrollment:my_schedule')


@login_required
def my_schedule(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    terms   = Term.objects.order_by('-start_date')
    term_id = request.GET.get('term', '')

    enrollments = Enrollment.objects.filter(
        student=profile,
        status__in=[Enrollment.Status.ENROLLED, Enrollment.Status.WAITLISTED,
                    Enrollment.Status.PENDING]
    ).select_related('section__course', 'section__term',
                     'section__instructor', 'section__classroom')

    if term_id:
        enrollments = enrollments.filter(section__term_id=term_id)

    return render(request, 'enrollment/my_schedule.html', {
        'enrollments': enrollments,
        'terms': terms,
        'selected_term': term_id,
        'title': 'My Schedule',
    })


@login_required
def drop_course(request, enrollment_id):
    profile    = get_object_or_404(StudentProfile, user=request.user)
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, student=profile)
    if request.method == 'POST':
        try:
            EnrollmentService.drop_enrollment(enrollment, actor=request.user)
            try:
                from apps.notifications.services import NotificationService
                NotificationService.notify_drop(enrollment)
            except Exception:
                pass
            messages.success(request, f'{enrollment.section.course.code} dropped.')
        except RegistrationError as e:
            messages.error(request, str(e))
        return redirect('enrollment:my_schedule')
    return render(request, 'enrollment/confirm_action.html', {
        'enrollment': enrollment, 'action': 'drop',
        'title': f'Drop {enrollment.section.course.code}?',
    })


@login_required
def withdraw_course(request, enrollment_id):
    profile    = get_object_or_404(StudentProfile, user=request.user)
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, student=profile)
    if request.method == 'POST':
        try:
            EnrollmentService.withdraw_enrollment(enrollment, actor=request.user)
            messages.success(request, f'Withdrawn from {enrollment.section.course.code}.')
        except RegistrationError as e:
            messages.error(request, str(e))
        return redirect('enrollment:my_schedule')
    return render(request, 'enrollment/confirm_action.html', {
        'enrollment': enrollment, 'action': 'withdraw',
        'title': f'Withdraw from {enrollment.section.course.code}?',
    })


@login_required
def enrollment_list(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('enrollment:my_schedule')

    qs = Enrollment.objects.select_related(
        'student__user', 'section__course', 'section__term'
    ).order_by('-enrolled_at')

    term_id = request.GET.get('term', '')
    status  = request.GET.get('status', '')
    q       = request.GET.get('q', '')

    if term_id:
        qs = qs.filter(section__term_id=term_id)
    if status:
        qs = qs.filter(status=status)
    if q:
        from django.db.models import Q
        qs = qs.filter(
            Q(student__student_id__icontains=q) |
            Q(student__user__first_name__icontains=q) |
            Q(student__user__last_name__icontains=q) |
            Q(section__course__code__icontains=q)
        )

    paginator = Paginator(qs, 25)
    page      = paginator.get_page(request.GET.get('page'))

    return render(request, 'enrollment/enrollment_list.html', {
        'page_obj': page,
        'terms': Term.objects.all(),
        'selected_term': term_id,
        'selected_status': status,
        'q': q,
        'status_choices': Enrollment.Status.choices,
        'title': 'All Enrollments',
    })


@login_required
def admin_enroll(request):
    """Registrar manually enrolls a student into a section."""
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('enrollment:enrollment_list')
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        section_id = request.POST.get('section_id')
        try:
            profile = StudentProfile.objects.get(student_id=student_id)
            section = Section.objects.get(pk=section_id)
            enr = EnrollmentService.enroll_student(profile, section, bypass_window=True)
            messages.success(request,
                f'{profile.student_id} enrolled in {section.course.code} [{enr.status}].')
        except (StudentProfile.DoesNotExist, Section.DoesNotExist):
            messages.error(request, 'Invalid student ID or section.')
        except RegistrationError as e:
            messages.error(request, str(e))
        return redirect('enrollment:enrollment_list')
    sections = Section.objects.select_related('course', 'term').order_by('-term__start_date', 'course__code')
    return render(request, 'enrollment/admin_enroll.html', {
        'sections': sections, 'title': 'Manual Enrollment'
    })


@login_required
def class_roster(request, section_id):
    """Class list for instructor or admin."""
    section = get_object_or_404(Section, pk=section_id)
    if request.user.role == User.Role.INSTRUCTOR and section.instructor != request.user:
        messages.error(request, 'Permission denied.')
        return redirect('students:instructor_dashboard')
    enrollments = Enrollment.objects.filter(
        section=section, status=Enrollment.Status.ENROLLED
    ).select_related('student__user', 'student__department').order_by('student__student_id')
    waitlist = Enrollment.objects.filter(
        section=section, status=Enrollment.Status.WAITLISTED
    ).select_related('student__user').order_by('waitlist_position')
    return render(request, 'enrollment/class_roster.html', {
        'section': section,
        'enrollments': enrollments,
        'waitlist': waitlist,
        'title': f'Roster – {section}',
    })
