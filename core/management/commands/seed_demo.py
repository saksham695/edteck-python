from django.core.management.base import BaseCommand

from core.models import User


class Command(BaseCommand):
    help = 'Create demo credentials for LearnHub roles'

    def handle(self, *args, **options):
        users = [
            ('admin@learnhub.com', 'admin123', User.Role.ADMIN),
            ('priya@learnhub.com', 'mentor123', User.Role.MENTOR),
            ('arjun@learnhub.com', 'mentee123', User.Role.MENTEE),
        ]
        for email, password, role in users:
            user, created = User.objects.get_or_create(
                username=email,
                defaults={'email': email, 'role': role, 'is_staff': role == User.Role.ADMIN, 'is_superuser': role == User.Role.ADMIN},
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created {email}'))
            else:
                self.stdout.write(f'Exists {email}')
