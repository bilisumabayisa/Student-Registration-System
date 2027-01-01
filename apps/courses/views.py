"""
Courses Views – Catalog, Section Management, Term Setup
"""
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from apps.accounts.models import User
from apps.students.models import Department
from .models import Course, Term, Section, Classroom
from .forms import CourseForm, TermForm, SectionForm, ClassroomForm


# ── Course Catalog (all roles) ────────────────────────────────────────────────

@login_required
def course_catalog(request):
    qs = Course.objects.filter(is_active=True).select_related('department').prefetch_related(
        'prerequisites', 'corequisites'
    )
    q       = request.GET.get('q', '')
    dept    = request.GET.get('dept', '')
    term_id = request.GET.get('term', '')

    if q:
        qs = qs.filter(Q(code__icontains=q) | Q(title__icontains=q))
    if dept:
        qs = qs.filter(department__code=dept)

    # Show sections for a specific term
    sections = None
    if term_id:
        sections = Section.objects.filter(term_id=term_id).select_related(
            'course', 'instructor', 'classroom'
        )
        if q:
            sections = sections.filter(Q(course__code__icontains=q) | Q(course__title__icontains=q))

    paginator = Paginator(qs, 20)
    page = paginator.get_page(request.GET.get('page'))

    return render(request, 'courses/catalog.html', {
        'page_obj': page,
        'sections': sections,
        'terms': Term.objects.order_by('-start_date')[:6],
        'selected_term': term_id,
        'departments': Department.objects.all(),
        'q': q, 'dept': dept,
        'title': 'Course Catalog',
    })


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk, is_active=True)
    sections = course.sections.select_related('term', 'instructor', 'classroom').order_by('-term__start_date')
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'sections': sections,
        'title': f'{course.code} – {course.title}',
    })


# ── Administrative Section & Term Management ──────────────────────────────────

@login_required
def term_list(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:catalog')
    terms = Term.objects.all()
    return render(request, 'courses/term_list.html', {'terms': terms, 'title': 'Academic Terms'})


@login_required
def term_create(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:term_list')
    form = TermForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Term created.')
        return redirect('courses:term_list')
    return render(request, 'courses/term_form.html', {'form': form, 'title': 'Create Term'})


@login_required
def term_edit(request, pk):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:term_list')
    term = get_object_or_404(Term, pk=pk)
    form = TermForm(request.POST or None, instance=term)
    if form.is_valid():
        form.save()
        messages.success(request, 'Term updated.')
        return redirect('courses:term_list')
    return render(request, 'courses/term_form.html', {'form': form, 'title': 'Edit Term', 'term': term})


@login_required
def course_create(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:catalog')
    form = CourseForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Course created.')
        return redirect('courses:catalog')
    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Create Course'})


@login_required
def course_edit(request, pk):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:catalog')
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if form.is_valid():
        form.save()
        messages.success(request, 'Course updated.')
        return redirect('courses:course_detail', pk=pk)
    return render(request, 'courses/course_form.html', {'form': form, 'course': course, 'title': 'Edit Course'})


@login_required
def section_list(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:catalog')
    sections = Section.objects.select_related('course', 'term', 'instructor', 'classroom').order_by(
        '-term__start_date', 'course__code'
    )
    term_filter = request.GET.get('term', '')
    if term_filter:
        sections = sections.filter(term_id=term_filter)
    paginator = Paginator(sections, 25)
    page = paginator.get_page(request.GET.get('page'))
    return render(request, 'courses/section_list.html', {
        'page_obj': page,
        'terms': Term.objects.all(),
        'selected_term': term_filter,
        'title': 'Section Management',
    })


@login_required
def section_create(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:section_list')
    form = SectionForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Section created.')
        return redirect('courses:section_list')
    return render(request, 'courses/section_form.html', {'form': form, 'title': 'Create Section'})


@login_required
def section_edit(request, pk):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:section_list')
    section = get_object_or_404(Section, pk=pk)
    form = SectionForm(request.POST or None, instance=section)
    if form.is_valid():
        form.save()
        messages.success(request, 'Section updated.')
        return redirect('courses:section_list')
    return render(request, 'courses/section_form.html', {
        'form': form, 'section': section, 'title': 'Edit Section'
    })


@login_required
def section_detail(request, pk):
    section = get_object_or_404(Section, pk=pk)
    enrollments = section.enrollments.select_related('student__user').order_by('student__student_id')
    return render(request, 'courses/section_detail.html', {
        'section': section,
        'enrollments': enrollments,
        'title': f'Section {section}',
    })


@login_required
def classroom_list(request):
    if request.user.role not in (User.Role.ADMIN, User.Role.REGISTRAR):
        messages.error(request, 'Permission denied.')
        return redirect('courses:catalog')
    classrooms = Classroom.objects.all()
    form = ClassroomForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Classroom added.')
        return redirect('courses:classroom_list')
    return render(request, 'courses/classroom_list.html', {
        'classrooms': classrooms, 'form': form, 'title': 'Classrooms'
    })
