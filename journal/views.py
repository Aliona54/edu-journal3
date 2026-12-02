from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from .models import Attendance, Group, Lesson, Student
from functools import wraps
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.db.models import Count, Q

from .forms import AttendanceForm, RegisterForm
from .models import Attendance, Student
from .decorators import teacher_required


def index(request):
    context = {
        'welcome': 'Добро пожаловать в систему!',
    }
    return render(request, 'journal/index.html', context)


def about(request):
    return render(request, 'journal/about.html')


def contacts(request):
    return render(request, 'journal/contacts.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Student.objects.create(
                name=user.get_full_name() or user.username,
                group=form.cleaned_data['group'],
                user_profile=user,
            )
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'journal/register.html', {'form': form})


def is_teacher(user):
    return user.is_authenticated and user.is_staff


@teacher_required
def add_attendance(request):
    if request.method == 'POST':
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('attendance_list')
    else:
        form = AttendanceForm()

    return render(request, 'journal/add_attendance.html', {'form': form})


@login_required
def attendance_list(request):
    attendances = Attendance.objects.select_related('student__group').order_by('-date')
    return render(
        request,
        'journal/attendance_list.html',
        {'attendances': attendances},
    )

@login_required
def profile(request):
    # Если зашел препод, кидаем его на главную (у преподов нет кабинета студента)
    if request.user.is_teacher():
        return redirect('home')
    
    # Берем профиль студента прямо из текущего пользователя (не из URL!)
    student = (
        request.user.student_profile 
        if request.user.is_student() else None
    )
    
    return render(
        request, 
        'journal/profile.html', 
        {'student': student}
    )

@teacher_required
def attendance_stats(request):
    stats = (
        Student.objects.select_related('group')
        .annotate(
            total=Count('attendance'),
            attended=Count('attendance', filter=Q(attendance__present=True)),
            absences=Count('attendance', filter=Q(attendance__present=False)),
        )
        .order_by('-absences', 'name')
    )
    
    # Считаем проценты в Python
    for student in stats:
        student.attendance_percent = (
            student.attended * 100 / student.total 
            if student.total else None
        )
        
    return render(request, 'journal/stats.html', {'stats': stats})

def student_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_active or user.is_teacher() or not user.is_student():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return login_required(wrapped)

@teacher_required
def teacher_groups(request):
    teacher = request.user.teacher_profile
    groups = (Group.objects.filter(lessons__teacher=teacher).distinct().order_by('name', 'pk'))
    page_obj = Paginator(groups, 10).get_page(request.GET.get('page'))
    return render(request, 'journal/teacher_groups.html', {'page_obj': page_obj})

@teacher_required
def teacher_group_students(request, group_id):
    teacher = request.user.teacher_profile
    allowed = Group.objects.filter(lessons__teacher=teacher).distinct()
    group = get_object_or_404(allowed, pk=group_id)
    students = (Student.objects.filter(group=group).select_related('user_profile').order_by('name', 'pk'))
    page_obj = Paginator(students, 20).get_page(request.GET.get('page'))
    return render(request, 'journal/teacher_group_students.html', {'group': group, 'page_obj': page_obj})

@teacher_required
def teacher_lessons(request):
    lessons = Lesson.objects.filter(teacher=request.user.teacher_profile).order_by('-date')
    return render(request, 'journal/teacher_lessons.html', {'lessons': lessons})

@student_required
def student_attendance(request):
    student = request.user.student_profile
    attendances = Attendance.objects.filter(student=student).select_related('lesson', 'lesson__subject').order_by('-date')
    return render(request, 'journal/student_attendance.html', {'attendances': attendances})