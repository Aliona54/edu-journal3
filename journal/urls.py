from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('accounts/register/', views.register, name='register'),
    path('attendance/add/', views.add_attendance, name='attendance_add'),
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('profile/', views.profile, name='profile'),
    path('attendance/stats/', views.attendance_stats, name='attendance_stats'),
    path('teacher/groups/', views.teacher_groups, name='teacher_groups'),
    path('teacher/groups/<int:group_id>/', views.teacher_group_students, name='teacher_group_students'),
    path('teacher/lessons/', views.teacher_lessons, name='teacher_lessons'),
    path('student/attendance/', views.student_attendance, name='student_attendance'),
]