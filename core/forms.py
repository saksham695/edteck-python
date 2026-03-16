from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Assignment, Course, Lecture, Module


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'subject', 'difficulty']


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['title', 'order']


class LectureForm(forms.ModelForm):
    class Meta:
        model = Lecture
        fields = ['title', 'video_url', 'order']


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['question', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option']
