import json
from datetime import datetime

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import parsers, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, IsTeacher
from apps.recommendations.models import Recommendation

from .models import ActivityEvent, Alert, Course, Enrollment, StudentMetricDaily, StudentProfile
from .serializers import AdminOverviewSerializer, CourseSerializer, StudentOverviewSerializer, TeacherOverviewSerializer
from .services import (
    anonymize_identifier,
    build_admin_dashboard,
    build_student_dashboard,
    build_teacher_dashboard,
    import_csv,
    publish_dashboard_event,
)


User = get_user_model()


class UploadCSVView(APIView):
    parser_classes = [parsers.MultiPartParser]
    permission_classes = [IsAdmin | IsTeacher]

    def post(self, request):
        serializer = import_csv(request.FILES["file"])
        return Response(serializer)


class CourseListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        courses = Course.objects.all().order_by("title")
        return Response(CourseSerializer(courses, many=True).data)


class StudentDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        student = request.user
        if student.role != "student":
            return Response({"detail": "Student role required."}, status=status.HTTP_403_FORBIDDEN)
        payload = build_student_dashboard(student)
        return Response(StudentOverviewSerializer(payload).data)


class TeacherDashboardView(APIView):
    permission_classes = [IsTeacher | IsAdmin]

    def get(self, request):
        payload = build_teacher_dashboard(request.user)
        return Response(TeacherOverviewSerializer(payload).data)


class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        payload = build_admin_dashboard()
        return Response(AdminOverviewSerializer(payload).data)


class StreamIngestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        if request.headers.get("X-Service-Token") != settings.INTERNAL_SERVICE_TOKEN:
            return Response({"detail": "Invalid service token."}, status=status.HTTP_401_UNAUTHORIZED)

        event_type = request.data["event_type"]
        student = User.objects.get(id=request.data["student_id"])
        course = Course.objects.get(id=request.data["course_id"])
        metric_date = datetime.fromisoformat(request.data["event_time"]).date()
        with transaction.atomic():
            ActivityEvent.objects.create(
                student=student,
                course=course,
                event_type=event_type,
                duration_seconds=int(request.data.get("duration_seconds", 0)),
                clicks=int(request.data.get("clicks", 0)),
                score=float(request.data.get("score", 0)),
                metadata=request.data.get("metadata", {}),
                event_time=datetime.fromisoformat(request.data["event_time"]),
            )
            metric, _ = StudentMetricDaily.objects.get_or_create(
                student=student,
                course=course,
                metric_date=metric_date,
                defaults={
                    "total_time_spent": 0,
                    "clicks": 0,
                    "assessment_score": 0,
                    "predicted_score": 0,
                    "cluster_label": "steady",
                    "risk_level": "low",
                },
            )
            metric.total_time_spent += float(request.data.get("duration_seconds", 0)) / 60.0
            metric.clicks += int(request.data.get("clicks", 0))
            if request.data.get("score") is not None:
                metric.assessment_score = float(request.data.get("score", 0))
            if request.data.get("predicted_score") is not None:
                metric.predicted_score = float(request.data.get("predicted_score"))
            if request.data.get("cluster_label"):
                metric.cluster_label = request.data["cluster_label"]
            if request.data.get("risk_level"):
                metric.risk_level = request.data["risk_level"]
            metric.save()

            enrollment, _ = Enrollment.objects.get_or_create(student=student, course=course)
            enrollment.engagement_score = min(100, metric.total_time_spent + metric.clicks * 0.5)
            if metric.assessment_score:
                enrollment.average_score = metric.assessment_score
            enrollment.progress = min(100, max(enrollment.progress, metric.total_time_spent))
            enrollment.save()

            if request.data.get("alert_message"):
                Alert.objects.create(
                    student=student,
                    course=course,
                    severity=request.data.get("risk_level", "medium"),
                    message=request.data["alert_message"],
                    source="spark",
                )
        publish_dashboard_event(
            {
                "type": "activity_update",
                "student_id": student.id,
                "course_id": course.id,
                "risk_level": metric.risk_level,
                "predicted_score": metric.predicted_score,
            }
        )
        return Response({"status": "ingested"})


class PrivacyAnonymizeView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, student_id):
        student = User.objects.get(id=student_id)
        profile, _ = StudentProfile.objects.get_or_create(
            student=student,
            defaults={"anonymized_identifier": anonymize_identifier(student.email or student.username)},
        )
        profile.anonymized_identifier = anonymize_identifier(student.email or student.username)
        profile.save(update_fields=["anonymized_identifier"])
        return Response({"student_id": student.id, "anonymized_identifier": profile.anonymized_identifier})
