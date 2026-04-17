from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import ActivityEvent, Alert, Course, Enrollment, LearningResource, StudentMetricDaily


User = get_user_model()


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = "__all__"


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearningResource
        fields = "__all__"


class EnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = "__all__"


class MetricSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = StudentMetricDaily
        fields = "__all__"


class AlertSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    student_name = serializers.CharField(source="student.display_name", read_only=True)

    class Meta:
        model = Alert
        fields = ("id", "student", "student_name", "course", "severity", "message", "resolved", "source", "created_at")


class ActivityEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityEvent
        fields = "__all__"


class StudentOverviewSerializer(serializers.Serializer):
    profile = serializers.DictField()
    enrollments = EnrollmentSerializer(many=True)
    metrics = MetricSerializer(many=True)
    alerts = AlertSerializer(many=True)
    recommendations = serializers.ListField()


class TeacherOverviewSerializer(serializers.Serializer):
    class_snapshot = serializers.DictField()
    at_risk_students = serializers.ListField()
    alerts = AlertSerializer(many=True)
    trend_points = serializers.ListField()


class AdminOverviewSerializer(serializers.Serializer):
    system_overview = serializers.DictField()
    usage = serializers.ListField()
    privacy = serializers.DictField()
