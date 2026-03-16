# LearnHub - Django EdTech Platform

LearnHub is an online EdTech platform for coaching centres, implemented using **Python + Django** with role-based workflows and progress tracking.

## Roles
- **Admin**: Onboard mentors, approve/reject submitted courses.
- **Mentor**: Create courses with nested modules, video lectures, and MCQ assignments.
- **Mentee**: Browse/search/filter approved courses, enroll, and track completion progress.

## Core Capabilities
- Course structure: **Course → Modules → Lectures → MCQ Assignments**
- Approval workflow: **Mentor submits, Admin reviews and approves/rejects**
- Search/filter: subject, difficulty, mentor, rating threshold, free-text query
- Progress tracking: completion % per enrolled course
- Role-based authentication and routing
- CSS variable design system for UI styling

## Tech Stack
- Python 3
- Django 5
- SQLite
- Django Templates + CSS Variables

## Quick Start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

## Demo Credentials
| Role | Email | Password |
|---|---|---|
| Admin | admin@learnhub.com | admin123 |
| Mentor | priya@learnhub.com | mentor123 |
| Mentee | arjun@learnhub.com | mentee123 |

## URL Overview
- `/login/` Login page
- `/` Dashboard (role-aware)
- `/courses/` Browse courses (mentee)
- `/mentor/courses/create/` Mentor course creation
- `/admin/courses/<id>/approve|reject/` Admin review endpoints
