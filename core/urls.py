from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import (
    EmailLoginView,
    course_detail,
    course_list,
    create_course,
    dashboard,
    edit_course,
    enroll_course,
    review_course,
)

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('login/', EmailLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('courses/', course_list, name='course_list'),
    path('courses/<int:course_id>/', course_detail, name='course_detail'),
    path('courses/<int:course_id>/enroll/', enroll_course, name='enroll_course'),
    path('mentor/courses/create/', create_course, name='create_course'),
    path('mentor/courses/<int:course_id>/edit/', edit_course, name='edit_course'),
    path('admin/courses/<int:course_id>/<str:decision>/', review_course, name='review_course'),
]
