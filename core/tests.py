from django.test import Client, TestCase
from django.urls import reverse

from .models import Course, Enrollment, Lecture, LectureProgress, Module, User


class LearnHubFlowTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='admin@learnhub.com', password='admin123', role=User.Role.ADMIN)
        self.mentor = User.objects.create_user(username='priya@learnhub.com', password='mentor123', role=User.Role.MENTOR)
        self.mentee = User.objects.create_user(username='arjun@learnhub.com', password='mentee123', role=User.Role.MENTEE)

    def test_mentor_submit_admin_approve(self):
        self.client.login(username=self.mentor.username, password='mentor123')
        self.client.post(reverse('create_course'), {
            'title': 'Physics Basics',
            'description': 'A starter course',
            'subject': 'Physics',
            'difficulty': Course.Difficulty.BEGINNER,
        })
        course = Course.objects.get(title='Physics Basics')
        self.client.post(reverse('edit_course', args=[course.id]), {'action': 'submit'})
        course.refresh_from_db()
        self.assertEqual(course.status, Course.Status.SUBMITTED)

        self.client.logout()
        self.client.login(username=self.admin.username, password='admin123')
        self.client.get(reverse('review_course', args=[course.id, 'approve']))
        course.refresh_from_db()
        self.assertEqual(course.status, Course.Status.APPROVED)

    def test_mentee_enrollment_and_progress(self):
        course = Course.objects.create(
            title='Math 101',
            description='Course',
            subject='Math',
            difficulty=Course.Difficulty.BEGINNER,
            mentor=self.mentor,
            status=Course.Status.APPROVED,
        )
        module = Module.objects.create(course=course, title='M1', order=1)
        lecture = Lecture.objects.create(module=module, title='L1', video_url='https://example.com/video', order=1)

        self.client.login(username=self.mentee.username, password='mentee123')
        self.client.get(reverse('enroll_course', args=[course.id]))
        enrollment = Enrollment.objects.get(course=course, mentee=self.mentee)
        self.assertTrue(LectureProgress.objects.filter(enrollment=enrollment, lecture=lecture).exists())

        self.client.post(reverse('course_detail', args=[course.id]), {'lecture_id': lecture.id})
        self.assertTrue(LectureProgress.objects.get(enrollment=enrollment, lecture=lecture).is_completed)
