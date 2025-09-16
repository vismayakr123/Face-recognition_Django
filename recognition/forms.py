# recognition/forms.py
from django import forms

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

from .models import Course

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['course_id', 'course_name', 'course_description']


from django import forms

class LoginForm(forms.Form):
    username = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


from django import forms
from .models import ClassModel  # Make sure this model exists

class ClassForm(forms.ModelForm):
    class Meta:
        model = ClassModel
        fields = ['class_id', 'class_name', 'course']


from django import forms

from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['register_number', 'name', 'email', 'phone_number', 'date_of_birth', 'gender', 'profile_picture']

from django import forms
from .models import Faculty

class FacultyForm(forms.ModelForm):
    class Meta:
        model = Faculty
        fields = ['name', 'email', 'phone_number']
from .models import Attendance

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'date', 'timetable', 'hour', 'start_time', 'end_time', 'status']  # Remove 'holiday' if not in model
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(choices=[('Present', 'Present'), ('Absent', 'Absent')], attrs={'class': 'form-control'}),
            'holiday': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)  # Optional but common

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]



from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = '__all__'
        widgets = {
            'date_of_birth': forms.DateInput(
                attrs={
                    'type': 'date',
                    'class': 'form-control'
                }
            )
        }


# from django import forms
# from django.contrib.auth.forms import UserCreationForm
# from django.contrib.auth.models import User

# class CustomUserCreationForm(UserCreationForm):
#     def __init__(self, *args, **kwargs):
#         super(CustomUserCreationForm, self).__init__(*args, **kwargs)
#         # Removing the help text for the fields
#         self.fields['username'].help_text = None
#         self.fields['password1'].help_text = 'Your password must contain at least 8 characters.'
#         self.fields['password2'].help_text = 'Enter the same password as before, for verification.'

#     class Meta:
#         model = User
#         fields = ['username', 'password1', 'password2']
