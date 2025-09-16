from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home & Auth
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.user_login, name="login"),
    path("register/", views.register_face, name="register"),

    # Students & Faculty
    path("students/", views.student_list, name="student_list"),
    path("add-student/", views.add_student, name="add_student"),
    path("faculty/", views.faculty_list, name="faculty_list"),
    path("faculty/add/", views.add_faculty, name="add_faculty"),

    # Classes & Courses
    path("classes/", views.class_list, name="class_list"),
    path("add-class/", views.add_class, name="add_class"),
    path("courses/", views.course_list, name="course_list"),
    path("add-course/", views.add_course, name="add_course"),

    # Attendance
    path("attendance/", views.attendance_list, name="attendance_list"),
    path("attendance/add/", views.add_attendance, name="add_attendance"),
    path("mark-attendance/", views.mark_attendance_today, name="mark_attendance"),
    path("schedule-photo-capture/", views.schedule_photo_capture, name="schedule_photo_capture"),
    path("schedule-attendance-task/", views.schedule_attendance_task, name="schedule_attendance_task"),

    # Captured Images
    path("captured-images/", views.captured_images_view, name="captured_images"),
    path("captured-images/<str:date>/", views.captured_images_view, name="captured_images_date"),
    path("captured-images/<str:date>/<str:hour>/", views.captured_images_view, name="captured_images_hour"),

    # User Management
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.add_user, name="add_user"),

    # Password Reset
    path("password-reset/", auth_views.PasswordResetView.as_view(template_name="password_reset.html"), name="password_reset"),
    path("password-reset/done/", auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("password-reset-confirm/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("password-reset-complete/", auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
