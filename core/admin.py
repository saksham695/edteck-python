from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Assignment, Course, CourseRating, Enrollment, Lecture, LectureProgress, Module, User

admin.site.register(User, UserAdmin)
admin.site.register(Course)
admin.site.register(Module)
admin.site.register(Lecture)
admin.site.register(Assignment)
admin.site.register(Enrollment)
admin.site.register(LectureProgress)
admin.site.register(CourseRating)
