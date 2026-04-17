import csv
import hashlib
import io
from datetime import date

import requests
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Avg, Count, Sum

from .models import ActivityEvent, Alert, Course, Enrollment, StudentMetricDaily, StudentProfile
from apps.recommendations.models import Recommendation


User = get_user_model()


def anonymize_identifier(email: str) -> str:
    return hashlib.sha256(email.encode("utf-8")).hexdigest()


def publish_dashboard_event(payload: dict) -> None:
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "dashboard_updates",
        {"type": "analytics.update", "payload": payload},
    )


def import_csv(file_obj) -> dict:
    decoded = file_obj.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))
    imported = 0
    for row in reader:
        student, _ = User.objects.get_or_create(
            username=row["username"],
            defaults={
                "email": row["email"],
                "first_name": row["first_name"],
                "last_name": row["last_name"],
                "role": "student",
                "institution": row.get("institution", "Demo University"),
            },
        )
        if not student.has_usable_password():
            student.set_password("student1234")
            student.save(update_fields=["password"])
        StudentProfile.objects.get_or_create(
            student=student,
            defaults={
                "target_score": float(row.get("target_score", 82)),
                "preferred_subjects": row.get("preferred_subjects", "Math,Science").split(","),
                "learning_style": row.get("learning_style", "visual"),
                "anonymized_identifier": anonymize_identifier(student.email or student.username),
            },
        )
        course = Course.objects.get(id=int(row["course_id"]))
        Enrollment.objects.update_or_create(
            student=student,
            course=course,
            defaults={
                "progress": float(row["progress"]),
                "average_score": float(row["average_score"]),
                "engagement_score": float(row["engagement_score"]),
                "completed": row.get("completed", "false").lower() == "true",
            },
        )
        StudentMetricDaily.objects.update_or_create(
            student=student,
            course=course,
            metric_date=date.fromisoformat(row["metric_date"]),
            defaults={
                "total_time_spent": float(row["total_time_spent"]),
                "clicks": int(row["clicks"]),
                "assessment_score": float(row["average_score"]),
                "predicted_score": float(row.get("predicted_score", row["average_score"])),
                "cluster_label": row.get("cluster_label", "steady"),
                "risk_level": row.get("risk_level", "low"),
            },
        )
        imported += 1
    return {"imported_rows": imported}


def fetch_ml_summary(student_id: int) -> dict:
    response = requests.get(f"{settings.ML_SERVICE_URL}/students/{student_id}/summary", timeout=15)
    response.raise_for_status()
    return response.json()


def build_student_dashboard(student) -> dict:
    enrollments = Enrollment.objects.filter(student=student).select_related("course")
    metrics = StudentMetricDaily.objects.filter(student=student).select_related("course").order_by("-metric_date")[:10]
    alerts = Alert.objects.filter(student=student, resolved=False).select_related("course").order_by("-created_at")[:5]
    recommendations = Recommendation.objects.filter(student=student).select_related("course").order_by("-score")[:5]
    recs = [
        {
            "course_id": rec.course_id,
            "course_title": rec.course.title,
            "reason": rec.reason,
            "score": rec.score,
            "path_stage": rec.path_stage,
        }
        for rec in recommendations
    ]
    return {
        "profile": {
            "name": student.display_name,
            "role": student.role,
            "institution": student.institution,
        },
        "enrollments": enrollments,
        "metrics": metrics,
        "alerts": alerts,
        "recommendations": recs,
    }


def build_teacher_dashboard(teacher) -> dict:
    class_snapshot = Enrollment.objects.aggregate(
        active_students=Count("student", distinct=True),
        avg_progress=Avg("progress"),
        avg_score=Avg("average_score"),
        avg_engagement=Avg("engagement_score"),
    )
    at_risk = StudentMetricDaily.objects.filter(risk_level__in=["high", "medium"]).select_related("student", "course").order_by("-metric_date")[:10]
    alerts = Alert.objects.filter(resolved=False).select_related("student", "course").order_by("-created_at")[:10]
    trend_points = list(
        StudentMetricDaily.objects.values("metric_date")
        .order_by("metric_date")
        .annotate(avg_score=Avg("assessment_score"), avg_engagement=Avg("total_time_spent"))[:14]
    )
    at_risk_students = [
        {
            "student_id": item.student_id,
            "student_name": item.student.display_name,
            "course_title": item.course.title,
            "predicted_score": item.predicted_score,
            "risk_level": item.risk_level,
        }
        for item in at_risk
    ]
    return {
        "class_snapshot": class_snapshot,
        "at_risk_students": at_risk_students,
        "alerts": alerts,
        "trend_points": trend_points,
    }


def build_admin_dashboard() -> dict:
    system_overview = {
        "users": User.objects.count(),
        "students": User.objects.filter(role="student").count(),
        "teachers": User.objects.filter(role="teacher").count(),
        "courses": Course.objects.count(),
        "events_ingested": ActivityEvent.objects.count(),
        "active_alerts": Alert.objects.filter(resolved=False).count(),
    }
    usage = list(
        StudentMetricDaily.objects.values("metric_date")
        .order_by("metric_date")
        .annotate(total_minutes=Sum("total_time_spent"), avg_score=Avg("assessment_score"))[:14]
    )
    privacy = {
        "gdpr_ready": True,
        "iso_27001_controls": ["access_control", "audit_logging", "encryption_in_transit"],
        "iso_21001_alignment": ["learner_support", "outcome_monitoring", "continuous_improvement"],
    }
    return {"system_overview": system_overview, "usage": usage, "privacy": privacy}
