from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.analytics.models import Course, Enrollment, LearningResource, StudentMetricDaily, StudentProfile
from apps.analytics.services import anonymize_identifier
from apps.recommendations.models import Recommendation


User = get_user_model()


class Command(BaseCommand):
    help = "Seeds demo users, courses, metrics, and recommendations."

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "role": "admin", "is_staff": True, "is_superuser": True},
        )
        admin.set_password("admin1234")
        admin.save()

        teacher, _ = User.objects.get_or_create(
            username="teacher",
            defaults={"email": "teacher@example.com", "role": "teacher", "first_name": "Tara", "last_name": "Shah"},
        )
        teacher.set_password("teacher1234")
        teacher.save()

        student_payloads = [
            ("student1", "Aanya", "Rao", "aanya@example.com", ["Mathematics", "Science"]),
            ("student2", "Rohit", "Das", "rohit@example.com", ["Mathematics", "Data Science"]),
            ("student3", "Meera", "Nair", "meera@example.com", ["Science", "Language Arts"]),
        ]

        students = []
        for username, first_name, last_name, email, preferred in student_payloads:
            student, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": email,
                    "role": "student",
                    "first_name": first_name,
                    "last_name": last_name,
                    "institution": "Demo University",
                },
            )
            student.set_password("student1234")
            student.save()
            StudentProfile.objects.get_or_create(
                student=student,
                defaults={
                    "target_score": 85,
                    "preferred_subjects": preferred,
                    "learning_style": "adaptive",
                    "anonymized_identifier": anonymize_identifier(email),
                },
            )
            students.append(student)

        course_payloads = [
            {
                "title": "Foundations of Algebra",
                "subject": "Mathematics",
                "level": "Beginner",
                "difficulty": "medium",
                "duration_hours": 24,
                "tags": "math,algebra,logic,practice",
                "description": "Strengthen algebra fundamentals and equation solving.",
            },
            {
                "title": "Applied Data Literacy",
                "subject": "Data Science",
                "level": "Intermediate",
                "difficulty": "medium",
                "duration_hours": 30,
                "tags": "data,statistics,visualization,analytics",
                "description": "Interpret data, build intuition, and communicate insights.",
            },
            {
                "title": "Physics Problem Solving Lab",
                "subject": "Science",
                "level": "Intermediate",
                "difficulty": "hard",
                "duration_hours": 36,
                "tags": "physics,problem-solving,lab,science",
                "description": "Practice structured reasoning across mechanics and energy.",
            },
            {
                "title": "Reading Comprehension Accelerator",
                "subject": "Language Arts",
                "level": "Beginner",
                "difficulty": "medium",
                "duration_hours": 18,
                "tags": "reading,language,comprehension,reflection",
                "description": "Improve reading stamina, inference, and structured reflection.",
            },
            {
                "title": "Personalized Exam Strategy Studio",
                "subject": "Academic Skills",
                "level": "Advanced",
                "difficulty": "hard",
                "duration_hours": 16,
                "tags": "assessment,planning,strategy,confidence",
                "description": "Build time management and self-regulated study strategies.",
            },
        ]

        courses = []
        for payload in course_payloads:
            course, _ = Course.objects.get_or_create(title=payload["title"], defaults=payload)
            LearningResource.objects.get_or_create(
                course=course,
                title=f"{course.title} Guided Practice",
                defaults={
                    "resource_type": "worksheet",
                    "url": f"https://example.com/resources/{course.id}",
                    "estimated_minutes": 35,
                },
            )
            courses.append(course)

        for student_index, student in enumerate(students):
            for course_index, course in enumerate(courses[:3]):
                progress = 40 + (student_index * 10) + (course_index * 8)
                score = 60 + (student_index * 9) + (course_index * 6)
                engagement = 55 + (student_index * 12)
                Enrollment.objects.update_or_create(
                    student=student,
                    course=course,
                    defaults={
                        "progress": progress,
                        "average_score": score,
                        "engagement_score": engagement,
                        "completed": False,
                    },
                )
                for offset in range(7):
                    metric_date = date.today() - timedelta(days=6 - offset)
                    StudentMetricDaily.objects.update_or_create(
                        student=student,
                        course=course,
                        metric_date=metric_date,
                        defaults={
                            "total_time_spent": 30 + offset * 4 + student_index * 6,
                            "clicks": 25 + offset * 3 + course_index * 4,
                            "assessment_score": score + offset,
                            "predicted_score": score + 5,
                            "cluster_label": ["steady", "focused", "needs_support"][student_index],
                            "risk_level": "medium" if score < 70 and offset > 3 else "low",
                        },
                    )

            for rec_index, course in enumerate(courses[3:]):
                Recommendation.objects.update_or_create(
                    student=student,
                    course=course,
                    defaults={
                        "reason": "Matched to the student's recent performance profile and learning preferences.",
                        "score": 78 - rec_index * 9 - student_index * 4,
                        "path_stage": "next_best_action" if rec_index == 0 else "stretch_goal",
                    },
                )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
