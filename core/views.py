from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AssignmentForm, CourseForm, LectureForm, ModuleForm
from .models import Assignment, Course, Enrollment, Lecture, LectureProgress, Module, User


class EmailLoginView(LoginView):
    template_name = 'core/login.html'

    def post(self, request, *args, **kwargs):
        request.POST = request.POST.copy()
        request.POST['username'] = request.POST.get('username', '').lower()
        return super().post(request, *args, **kwargs)


@login_required
def dashboard(request):
    role = request.user.role
    if role == User.Role.ADMIN:
        pending = Course.objects.filter(status=Course.Status.SUBMITTED)
        return render(request, 'core/dashboard_admin.html', {'pending': pending})
    if role == User.Role.MENTOR:
        courses = Course.objects.filter(mentor=request.user).annotate(module_count=Count('modules'))
        return render(request, 'core/dashboard_mentor.html', {'courses': courses})

    enrollments = Enrollment.objects.filter(mentee=request.user).select_related('course')
    progress = []
    for enrollment in enrollments:
        lectures = Lecture.objects.filter(module__course=enrollment.course).count()
        done = LectureProgress.objects.filter(enrollment=enrollment, is_completed=True).count()
        pct = int((done / lectures) * 100) if lectures else 0
        progress.append({'course': enrollment.course, 'percentage': pct})
    return render(request, 'core/dashboard_mentee.html', {'progress': progress})


@login_required
def course_list(request):
    if request.user.role != User.Role.MENTEE:
        return HttpResponseForbidden('Mentees only')

    queryset = Course.objects.filter(status=Course.Status.APPROVED)
    search = request.GET.get('q', '')
    subject = request.GET.get('subject', '')
    difficulty = request.GET.get('difficulty', '')
    mentor = request.GET.get('mentor', '')
    min_rating = request.GET.get('rating', '')

    if search:
        queryset = queryset.filter(Q(title__icontains=search) | Q(description__icontains=search))
    if subject:
        queryset = queryset.filter(subject__iexact=subject)
    if difficulty:
        queryset = queryset.filter(difficulty=difficulty)
    if mentor:
        queryset = queryset.filter(mentor__username__icontains=mentor)

    courses = []
    for course in queryset:
        rating = course.average_rating
        if min_rating and rating < float(min_rating):
            continue
        courses.append(course)

    return render(request, 'core/course_list.html', {'courses': courses})


@login_required
def create_course(request):
    if request.user.role != User.Role.MENTOR:
        return HttpResponseForbidden('Mentors only')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.mentor = request.user
            course.save()
            return redirect('edit_course', course_id=course.id)
    else:
        form = CourseForm()
    return render(request, 'core/create_course.html', {'form': form})


@login_required
def edit_course(request, course_id):
    course = get_object_or_404(Course, id=course_id, mentor=request.user)
    modules = course.modules.prefetch_related('lectures__assignment')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_module':
            form = ModuleForm(request.POST)
            if form.is_valid():
                module = form.save(commit=False)
                module.course = course
                module.save()
        elif action == 'add_lecture':
            form = LectureForm(request.POST)
            module = get_object_or_404(Module, id=request.POST.get('module_id'), course=course)
            if form.is_valid():
                lecture = form.save(commit=False)
                lecture.module = module
                lecture.save()
        elif action == 'add_assignment':
            form = AssignmentForm(request.POST)
            lecture = get_object_or_404(Lecture, id=request.POST.get('lecture_id'), module__course=course)
            if form.is_valid():
                Assignment.objects.update_or_create(lecture=lecture, defaults=form.cleaned_data)
        elif action == 'submit':
            course.status = Course.Status.SUBMITTED
            course.save(update_fields=['status'])
            messages.success(request, 'Course submitted for approval.')
            return redirect('dashboard')

    return render(request, 'core/edit_course.html', {
        'course': course,
        'modules': modules,
        'module_form': ModuleForm(),
        'lecture_form': LectureForm(),
        'assignment_form': AssignmentForm(),
    })


@login_required
def review_course(request, course_id, decision):
    if request.user.role != User.Role.ADMIN:
        return HttpResponseForbidden('Admins only')

    course = get_object_or_404(Course, id=course_id, status=Course.Status.SUBMITTED)
    if decision == 'approve':
        course.status = Course.Status.APPROVED
    else:
        course.status = Course.Status.REJECTED
    course.save(update_fields=['status'])
    return redirect('dashboard')


@login_required
def enroll_course(request, course_id):
    if request.user.role != User.Role.MENTEE:
        return HttpResponseForbidden('Mentees only')

    course = get_object_or_404(Course, id=course_id, status=Course.Status.APPROVED)
    enrollment, _ = Enrollment.objects.get_or_create(mentee=request.user, course=course)
    for lecture in Lecture.objects.filter(module__course=course):
        LectureProgress.objects.get_or_create(enrollment=enrollment, lecture=lecture)
    return redirect('course_detail', course_id=course.id)


@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id, status=Course.Status.APPROVED)
    enrollment = Enrollment.objects.filter(mentee=request.user, course=course).first()

    if request.method == 'POST' and enrollment:
        lecture = get_object_or_404(Lecture, id=request.POST.get('lecture_id'), module__course=course)
        progress, _ = LectureProgress.objects.get_or_create(enrollment=enrollment, lecture=lecture)
        progress.is_completed = True
        progress.save(update_fields=['is_completed'])

    modules = course.modules.prefetch_related('lectures')
    completed = set()
    if enrollment:
        completed = set(
            LectureProgress.objects.filter(enrollment=enrollment, is_completed=True).values_list('lecture_id', flat=True)
        )

    return render(request, 'core/course_detail.html', {'course': course, 'modules': modules, 'completed': completed})
