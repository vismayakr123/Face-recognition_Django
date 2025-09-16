from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.contrib.auth import authenticate, logout
from django.contrib.auth.forms import PasswordResetForm
from django.apps import apps  # ✅ Use this to avoid circular imports
from datetime import date
from .models import Course, ClassModel, Student, Attendance, Admin, Faculty
from .forms import CourseForm, ClassForm, StudentForm, FacultyForm, AttendanceForm
from .models import Course, ClassModel, Student, Faculty, Attendance  # ✅
# from django.contrib.auth.models import User
from django.contrib.auth import login
# from recognition.models import CustomUser



# from recognition.views import schedule_photo_capture
from celery import group
from .tasks import capture_photo_task
from .models import TimeTable
import logging
logger = logging.getLogger(__name__)

def my_view(request):
    if request.method == "GET":
        logger.info("Processing request")
def registration_frontend(request):
    return render(request, "registration_frontend.html")
from django.http import JsonResponse


def identification_frontend(request):
    return render(request, "identification_frontend.html")
def identify(request):
    return JsonResponse({"message": "Face identified successfully."})

def register_face(request):
    return JsonResponse({"message": "Face registered successfully."})

from django.contrib.auth.decorators import login_required


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')  # Ensure 'home' is defined in your URLs
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')

# ✅ Home View (requires login)
@login_required
def home(request):
    return render(request, 'home.html')  # Ensure 'home.html' exists

# ✅ Logout View
def logout_view(request):
    logout(request)
    return redirect("login")  # Make sure your login URL name is "login"

# ✅ Logout
def logout_view(request):
    logout(request)
    return redirect("login")


# ✅ Register
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully!")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "register.html", {"form": form})


# ✅ Password Reset
def password_reset(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            form.save(request=request)
            messages.success(request, "Password reset instructions sent to your email.")
            return redirect("login")
    else:
        form = PasswordResetForm()

    return render(request, "password_reset.html", {"form": form})


# ✅ Mark Attendance for a Given Day
from datetime import date
from django.http import JsonResponse
from django.apps import apps  # ✅ Avoid circular imports

def mark_attendance_for_day(attendance_date):
    Student = apps.get_model("recognition", "Student")
    TimeTable = apps.get_model("recognition", "TimeTable")
    Attendance = apps.get_model("recognition", "Attendance")

    students = Student.objects.all()
    timetable_entries = TimeTable.objects.order_by("hour")  # ✅ Ensure correct hour order

    attendance_created = 0  # ✅ Track new attendance records

    for student in students:  # ✅ First loop over students
        for timetable in timetable_entries:  # ✅ Then insert 5 hours sequentially for each student
            if not Attendance.objects.filter(student=student, date=attendance_date, timetable=timetable).exists():
                Attendance.objects.create(
                    student=student,
                    date=attendance_date,
                    timetable=timetable,
                    hour=timetable.hour,
                    start_time=timetable.start_time,
                    end_time=timetable.end_time,
                    status="Absent"
                )
                attendance_created += 1

    return attendance_created  # ✅ Return count of new records
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Attendance, Student  # Import models
from datetime import date, datetime
from .models import  TimeTable

@csrf_exempt  # Allows requests from external scripts




def mark_attendance_today(request):
    if request.method != "GET":  # Change to POST if attendance is being modified
        return JsonResponse({"error": "Invalid request method"}, status=405)

    try:
        today = date.today()
        students = Student.objects.all()
        time_slots = TimeTable.objects.all()

        attendance_records = []

        for student in students:
            for slot in time_slots:
                logger.info(f"Creating attendance for {student.register_number}, Hour: {slot.hour}")


                attendance_records.append(
                    Attendance(
                        student=student,
                        date=today,
                        hour=slot.hour,
                        start_time=slot.start_time,
                        end_time=slot.end_time,
                        status="Present"
                    )
                )

        # Save attendance records in bulk to the database
        Attendance.objects.bulk_create(attendance_records)

        return JsonResponse({"message": "Attendance marked successfully!"}, status=201)

    except Exception as e:
        logger.error(f"Error marking attendance: {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


# ✅ User List


def user_list(request):
    users = User.objects.all()
    return render(request, "user_list.html", {"users": users})


from django.shortcuts import render
from django.http import JsonResponse

from django.contrib.auth import get_user_model  # ✅ Add this import

def user_list(request):
    User = get_user_model()  # ✅ This fetches the correct user model (auth_user)
    users = User.objects.all()  # ✅ Use this instead of CustomUser

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'partials/user_list_partial.html', {'users': users})
    else:
        return render(request, 'user_list.html', {'users': users})

# ✅ Add User
def add_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = request.POST.get("role")

        if username and email and password:
            User.objects.create_user(username=username, email=email, password=password)

            return redirect("user_list")

    return render(request, "add_user.html")


# ✅ Course List
def course_list(request):
    courses = Course.objects.all()
    return render(request, "course_list.html", {"courses": courses})


# ✅ Add Course
def add_course(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("course_list")
    else:
        form = CourseForm()

    return render(request, "add_course.html", {"form": form})


# ✅ Class List
def class_list(request):
    classes = ClassModel.objects.all()
    return render(request, "class_list.html", {"classes": classes})


# ✅ Add Class
def add_class(request):
    if request.method == "POST":
        form = ClassForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("class_list")
    else:
        form = ClassForm()

    return render(request, "add_class.html", {"form": form})


# ✅ Student List
def student_list(request):
    students = Student.objects.all()
    return render(request, "student_list.html", {"students": students})


# ✅ Add Student
def add_student(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("student_list")
    else:
        form = StudentForm()

    return render(request, "add_student.html", {"form": form})


# ✅ Faculty List
def faculty_list(request):
    faculties = Faculty.objects.all()
    return render(request, "faculty_list.html", {"faculties": faculties})


# ✅ Add Faculty
def add_faculty(request):
    if request.method == "POST":
        form = FacultyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("faculty_list")
    else:
        form = FacultyForm()

    return render(request, "add_faculty.html", {"form": form})


# ✅ Admin List
def admin_list(request):
    admins = Admin.objects.all()
    return render(request, "admin_list.html", {"admins": admins})
from .models import Attendance

def attendance_list(request):
    # ✅ Fetch attendance and order by student, then by hour (timetable__hour)
    attendance_records = Attendance.objects.all().order_by("student__name", "timetable__hour")

    return render(request, "attendance.html", {"attendance_records": attendance_records})


# ✅ Add Attendance
def add_attendance(request):
    if request.method == "POST":
        form = AttendanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("attendance_list")
    else:
        form = AttendanceForm()

    return render(request, "add_attendance.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")  # ✅ Redirect to home after login
        else:
            messages.error(request, "Invalid credentials")

    return render(request, "login.html")  # ✅ Ensure `login.html` exists in templates


from django.shortcuts import render
 # ✅ Import the Login model

def login_list(request):
    logins = Login.objects.all()  # ✅ Fetch all login records
    return render(request, 'login_list.html', {'logins': logins})





def schedule_attendance_task(request):
    """
    Schedules Celery tasks for capturing photos based on distinct hours, start_time, and end_time from TimeTable.
    """
    timetable_entries = TimeTable.objects.values("hour", "start_time", "end_time").distinct()
    
    task_results = []

    for entry in timetable_entries:
        hour = entry["hour"]
        start_time = entry["start_time"]
        end_time = entry["end_time"]
        folder_location = f"attendance_photos/class_{hour}/"  # Modify as needed

        task = capture_photo_task.apply_async(args=[hour, start_time, end_time, folder_location])
        task_results.append({"hour": hour, "start_time": start_time, "end_time": end_time, "task_id": task.id})

    return JsonResponse({"message": "Photo capture tasks scheduled", "tasks": task_results})



from django.http import JsonResponse
def schedule_photo_capture(request):
    return JsonResponse({"message": "Photo capture task scheduled!"})

def schedule_attendance_task(request):
    return JsonResponse({"message": "Task scheduled successfully!"})



from django.shortcuts import render
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.contrib.auth.models import User  # or your custom user model
from .models import Student, Faculty, Course, ClassModel  # etc.

def user_list(request):
    users = User.objects.all()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        html = render_to_string('user_list.html', {'users': users})
        return JsonResponse({'html': html})
    return render(request, 'user_list.html', {'users': users})



def user_list_view(request):
    users = User.objects.all()
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'user_list.html', {'users': users})
    return redirect('home')  # fallback if not AJAX





# from django.shortcuts import render, redirect
# from django.contrib.auth.views import LoginView
# from django.contrib.auth import authenticate, login
# from django.http import HttpResponse

# class CustomLoginView(LoginView):
#     template_name = 'login.html'  # Your custom login template
#     redirect_authenticated_user = True
    
#     def form_valid(self, form):
#         user = form.get_user()
#         if user.is_student:
#             return redirect('student_dashboard')  # Redirect to student dashboard
#         elif user.is_faculty:
#             return redirect('faculty_dashboard')  # Redirect to faculty dashboard
#         elif user.is_admin:
#             return redirect('admin_dashboard')  # Redirect to admin dashboard
#         return super().form_valid(form)



# def student_dashboard(request):
#     student_attendance = Attendance.objects.filter(student=request.user)
#     return render(request, 'student_dashboard.html', {'attendance': student_attendance})

# def faculty_dashboard(request):
#     courses = Course.objects.filter(faculty=request.user)
#     return render(request, 'faculty_dashboard.html', {'courses': courses})

# def admin_dashboard(request):
#     all_users = CustomUser.objects.all()
#     return render(request, 'admin_dashboard.html', {'users': all_users})



# @login_required
# def student_dashboard(request):
#     if not request.user.is_student:
#         return HttpResponseForbidden('You are not authorized to view this page.')
    
#     # Logic for retrieving student-specific data
#     student_attendance = Attendance.objects.filter(student=request.user)
    
#     # Rendering the student dashboard template with attendance data
#     return render(request, 'student_dashboard.html', {'attendance': student_attendance})





# from django.shortcuts import render, redirect
# from django.contrib.auth import authenticate, login
# from django.contrib import messages

# def student_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
#         if user is not None and user.is_student:
#             login(request, user)
#             return redirect('student_dashboard')  # Change this to your actual dashboard route
#         else:
#             messages.error(request, "Invalid credentials or not a student.")
#     return render(request, 'student_login.html')



# from django.shortcuts import render, redirect
# from django.contrib.auth import authenticate, login
# from django.contrib import messages

# def faculty_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
#         if user is not None and user.is_faculty:
#             login(request, user)
#             return redirect('faculty_dashboard')  # Replace with your actual view name
#         else:
#             messages.error(request, "Invalid credentials or not a faculty member.")
#     return render(request, 'faculty_login.html')

 

# from django.shortcuts import render, redirect
# from django.contrib.auth import authenticate, login
# from django.contrib import messages

# def admin_login(request):
#     if request.method == 'POST':
#         username = request.POST['username']
#         password = request.POST['password']
#         user = authenticate(request, username=username, password=password)
#         if user is not None and user.is_admin:
#             login(request, user)
#             return redirect('admin_dashboard')  # Replace with your actual admin dashboard view
#         else:
#             messages.error(request, "Invalid credentials or not an admin.")
#     return render(request, 'admin_login.html')



# from django.shortcuts import render
# from .models import Attendance

# def home(request):
#     if request.user.is_authenticated:
#         if request.user.is_student:
#             student_attendance = Attendance.objects.filter(student=request.user)
#             return render(request, 'home.html', {'student_attendance': student_attendance})
#         elif request.user.is_faculty:
#             # Fetch data for faculty
#             return render(request, 'home.html')
#         elif request.user.is_admin:
#             # Fetch data for admin
#             return render(request, 'home.html')
#     else:
#         return redirect('login')  # Redirect to the login page if not authenticated




# views.py
import os
from django.conf import settings
from django.shortcuts import render

def captured_images_view(request, date=None, hour=None):
    base_path = os.path.join(settings.MEDIA_ROOT, 'captured_images')
    
    if date and hour:
        # Show images in the selected hour folder
        img_folder = os.path.join(base_path, date, hour)
        images = [
            os.path.join(settings.MEDIA_URL, 'captured_images', date, hour, img)
            for img in sorted(os.listdir(img_folder))
            if img.lower().endswith(('.jpg', '.jpeg', '.png'))
        ]
        return render(request, 'captured_images.html', {'images': images, 'date': date, 'hour': hour})
    
    elif date:
        # Show hour folders under a date
        hours = sorted(os.listdir(os.path.join(base_path, date)))
        return render(request, 'captured_images_hours.html', {'hours': hours, 'date': date})
    
    else:
        # Show date folders
        dates = sorted(os.listdir(base_path))
        return render(request, 'captured_images_dates.html', {'dates': dates})

# views.py

from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')  # Redirect after successful sign up
    else:
        form = UserCreationForm()
    return render(request, 'sign_up.html', {'form': form})



# recognition/views.py

from django.shortcuts import render, redirect
from django.http import HttpResponse
import cv2
from insightface.app import FaceAnalysis
import numpy as np
import redis


from django.shortcuts import render

def register_face(request):
    return render(request, 'face_register.html')  # template must exist


REDIS_HASH_NAME = 'salman_home'
REDIS_HOST = 'localhost'
REDIS_PORT = 6379

app = FaceAnalysis(name='buffalo_l', providers=['CUDAExecutionProvider'])
app.prepare(ctx_id=0, det_size=(640, 640), det_thresh=0.5)

def register_face(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        student_id = request.POST.get('student_id')

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return HttpResponse("Webcam could not be accessed.")

        ret, frame = cap.read()
        cap.release()
        if not ret:
            return HttpResponse("Failed to capture image.")

        faces = app.get(frame)
        if not faces:
            return HttpResponse("No face detected. Please try again.")

        embedding = faces[0]['embedding']
        embedding_bytes = embedding.astype(np.float32).tobytes()
        key = f"{name}#{student_id}"

        redis_conn = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT)
        redis_conn.hset(REDIS_HASH_NAME, key, embedding_bytes)

        return HttpResponse("✅ Face registered successfully.")

    return render(request, 'face_register.html')
