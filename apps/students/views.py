"""
Student Views – Dashboards, Profile, Document Upload, Change Requests
"""
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.core.paginator import Paginator
from django.db.models import Q

from apps.accounts.models import User
from apps.enrollment.models import Enrollment
from .models import (
    StudentProfile, EmergencyContact, StudentDocument,
    StudentHold, ProfileChangeRequest, Department
)
from .forms import (
    StudentProfileForm, EmergencyContactForm, DocumentUploadForm,
    ProfileChangeRequestForm, StudentProfileUpdateForm
)


# ── Role-based Dashboard Dispatchers ─────────────────────────────────────────

@login_required
def student_dashboard(request):
    # Check if user is a student or handle missing profile gracefully
    try:
        profile = StudentProfile.objects.get(user=request.user)
    except StudentProfile.DoesNotExist:
        messages.warning(request, 'Please complete your student profile first.')
        return redirect('students:profile_edit') # Adjust to your profile creation/edit URL name

    enrollments = Enrollment.objects.filter(
        student=profile, status__in=['enrolled', 'waitlisted']
    ).select_related('section__course', 'section__term').order_by('section__term__start_date')
    holds = profile.active_holds

    return render(request, 'students/student_dashboard.html', {
        'profile': profile,
        'enrollments': enrollments,
        'holds': holds,
        'title': 'Student Dashboard',
    })


@login_required
def admin_dashboard(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        return redirect('students:student_dashboard')

    total_students = StudentProfile.objects.filter(enrollment_status='active').count()
    pending_docs   = StudentDocument.objects.filter(status='pending').count()
    pending_changes = ProfileChangeRequest.objects.filter(status='pending').count()
    active_holds   = StudentHold.objects.filter(is_active=True).count()
    recent_enrollments = Enrollment.objects.select_related(
        'student__user', 'section__course'
    ).order_by('-enrolled_at')[:10]

    return render(request, 'students/admin_dashboard.html', {
        'total_students': total_students,
        'pending_docs': pending_docs,
        'pending_changes': pending_changes,
        'active_holds': active_holds,
        'recent_enrollments': recent_enrollments,
        'title': 'Administration Dashboard',
    })


@login_required
def registrar_dashboard(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        return redirect('students:student_dashboard')
    return admin_dashboard(request)


@login_required
def instructor_dashboard(request):
    if request.user.role != User.Role.INSTRUCTOR:
        return redirect('students:student_dashboard')
    from apps.courses.models import Section
    sections = Section.objects.filter(instructor=request.user).select_related('course', 'term')
    return render(request, 'students/instructor_dashboard.html', {
        'sections': sections,
        'title': 'Instructor Dashboard',
    })


# ── Student Profile ────────────────────────────────────────────────────────────

@login_required
def profile_detail(request, student_id=None):
    if student_id and request.user.role in (User.Role.ADMIN, User.Role.REGISTRAR):
        profile = get_object_or_404(StudentProfile, student_id=student_id)
    else:
        profile = get_object_or_404(StudentProfile, user=request.user)

    documents = profile.documents.all()
    contacts  = profile.emergency_contacts.all()
    holds     = profile.holds.all()
    change_requests = profile.change_requests.filter(status='pending')

    return render(request, 'students/profile_detail.html', {
        'profile': profile,
        'documents': documents,
        'contacts': contacts,
        'holds': holds,
        'change_requests': change_requests,
        'title': f'Profile – {profile.user.get_full_name()}',
    })


@login_required
def profile_edit(request):
    profile, created = StudentProfile.objects.get_or_create(user=request.user)
    form = StudentProfileUpdateForm(request.POST or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('students:profile_detail')
    return render(request, 'students/profile_edit.html', {'form': form, 'title': 'Edit Profile'})


@login_required
def request_critical_change(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    form = ProfileChangeRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        change = form.save(commit=False)
        change.student = profile
        change.save()
        messages.info(request, 'Your change request has been submitted for administrative review.')
        return redirect('students:profile_detail')
    return render(request, 'students/request_change.html', {
        'form': form, 'profile': profile, 'title': 'Request Profile Change'
    })


@login_required
def review_change_request(request, pk):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('students:admin_dashboard')
    change_req = get_object_or_404(ProfileChangeRequest, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            profile = change_req.student
            setattr(profile, change_req.field_name, change_req.requested_value)
            profile.save()
            change_req.status = 'approved'
        else:
            change_req.status = 'rejected'
        change_req.admin_notes = request.POST.get('notes', '')
        change_req.reviewed_by = request.user
        change_req.reviewed_at = timezone.now()
        change_req.save()
        messages.success(request, f'Change request {change_req.status}.')
        return redirect('students:admin_dashboard')
    return render(request, 'students/review_change.html', {
        'change_req': change_req, 'title': 'Review Change Request'
    })


# ── Document Upload ────────────────────────────────────────────────────────────

@login_required
def upload_document(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    form = DocumentUploadForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        doc = form.save(commit=False)
        doc.student = profile
        doc.save()
        messages.success(request, f'{doc.get_doc_type_display()} uploaded successfully. Awaiting review.')
        return redirect('students:profile_detail')
    return render(request, 'students/upload_document.html', {
        'form': form, 'profile': profile, 'title': 'Upload Document'
    })


@login_required
def review_document(request, pk):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('students:admin_dashboard')
    doc = get_object_or_404(StudentDocument, pk=pk)
    if request.method == 'POST':
        doc.status = request.POST.get('status', 'pending')
        doc.notes  = request.POST.get('notes', '')
        doc.reviewed_by = request.user
        doc.reviewed_at = timezone.now()
        doc.save()
        messages.success(request, f'Document marked as {doc.status}.')
        return redirect('students:profile_detail', student_id=doc.student.student_id)
    return render(request, 'students/review_document.html', {
        'doc': doc, 'title': 'Review Document'
    })


# ── Holds Management ──────────────────────────────────────────────────────────

@login_required
def manage_holds(request, student_id):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('students:student_dashboard')
    profile = get_object_or_404(StudentProfile, student_id=student_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        hold_id = request.POST.get('hold_id')
        if action == 'add':
            StudentHold.objects.create(
                student=profile,
                hold_type=request.POST.get('hold_type'),
                reason=request.POST.get('reason', ''),
                placed_by=request.user,
            )
            messages.warning(request, f'Hold placed on {profile.student_id}.')
        elif action == 'lift' and hold_id:
            hold = get_object_or_404(StudentHold, pk=hold_id, student=profile)
            hold.is_active = False
            hold.lifted_by = request.user
            hold.lifted_at = timezone.now()
            hold.save()
            messages.success(request, 'Hold lifted.')
        return redirect('students:profile_detail', student_id=student_id)
    return render(request, 'students/manage_holds.html', {
        'profile': profile, 'holds': profile.holds.all(), 'title': 'Manage Holds'
    })


# ── Student Directory (Admin) ─────────────────────────────────────────────────

@login_required
def student_list(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('students:student_dashboard')
    qs = StudentProfile.objects.select_related('user', 'program', 'department').order_by('student_id')
    
    q      = request.GET.get('q', '')
    status = request.GET.get('status', '')
    dept   = request.GET.get('dept', '')
    
    if q:
        qs = qs.filter(
            Q(student_id__icontains=q) |
            Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q) |
            Q(user__email__icontains=q)
        )
    if status:
        qs = qs.filter(enrollment_status=status)
    if dept:
        qs = qs.filter(department__code=dept)

    paginator = Paginator(qs, 25)
    page      = paginator.get_page(request.GET.get('page'))

    return render(request, 'students/student_list.html', {
        'page_obj': page, 'q': q, 'status': status, 'dept': dept,
        'departments': Department.objects.all(),
        'title': 'Student Directory',
    })