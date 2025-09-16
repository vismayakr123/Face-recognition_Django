from django.db import models


# ✅ Course Model
class Course(models.Model):
    # name = models.CharField(max_length=255)
    course_id = models.CharField(max_length=20, primary_key=True)
    course_name = models.CharField(max_length=100)
    course_description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.course_name
    

# ✅ TimeTable Model (Manages Hours)

class TimeTable(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True)  # ✅ Add this
    hour = models.IntegerField()  # 1, 2, 3, 4, 5
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.course.course_name} - Hour {self.hour}"
# ✅ Class Model
class ClassModel(models.Model):
    class_id = models.CharField(max_length=20, primary_key=True)
    class_name = models.CharField(max_length=100)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    def __str__(self):
        return self.class_name


# ✅ Student Model
class Student(models.Model):
    register_number = models.CharField(max_length=20, primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)  # Student belongs to a course
    date_of_birth = models.DateField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')])
    admission_year = models.IntegerField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='student_profiles/', null=True, blank=True)

    def __str__(self):
        return self.name


# ✅ Faculty Model

class Faculty(models.Model):
    id = models.AutoField(primary_key=True)  # Ensures Django uses 'id' as the primary key
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)

    def __str__(self):
        return self.name
    

    
# ✅ Admin Model
class Admin(models.Model):
    admin_id = models.CharField(max_length=20, primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)

    def __str__(self):
        return self.name


# ✅ Attendance Model (Linked with TimeTable)
class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    hour = models.IntegerField()
    timetable = models.ForeignKey(TimeTable, on_delete=models.CASCADE, null=True, blank=True)  # Add this line
    start_time = models.TimeField(null=False)
    end_time = models.TimeField(null=False)
    status = models.CharField(max_length=20, default="Absent")
    holiday = models.BooleanField(default=False)  # Add this if needed
    roll_number = models.CharField(max_length=20, null=True, blank=True)



def save(self, *args, **kwargs):
        if self.timetable:
            self.hour = self.timetable.hour  # ✅ Auto-fill hour
            self.start_time = self.timetable.start_time
            self.end_time = self.timetable.end_time
        super().save(*args, **kwargs)




# ✅ Login Model
# class Login(models.Model):
#     username = models.CharField(max_length=100, unique=True)
#     email = models.EmailField(unique=True)
#     password = models.CharField(max_length=255)
#     role = models.CharField(max_length=50, choices=[('Admin', 'Admin'), ('Student', 'Student'), ('Faculty', 'Faculty')])

#     def __str__(self):
#         return self.username
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
# from .models import Course, ClassModel, Student, Attendance, Admin, Login, Faculty

def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # or your dashboard page
        else:
            messages.error(request, "Invalid credentials")


# myapp/models.py
# from django.contrib.auth.models import AbstractUser
# from django.db import models

# class CustomUser(AbstractUser):
#     is_student = models.BooleanField(default=False)
#     is_faculty = models.BooleanField(default=False)
#     is_admin = models.BooleanField(default=False)

#     def __str__(self):
#         return self.username
