from django.conf import settings
from django.db import models


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Course(TimestampedModel):
    title = models.CharField(max_length=255)
    subject = models.CharField(max_length=120)
    level = models.CharField(max_length=120)
    difficulty = models.CharField(max_length=50)
    duration_hours = models.PositiveIntegerField(default=10)
    tags = models.TextField()
    description = models.TextField()

    def __str__(self):
        return self.title


class LearningResource(TimestampedModel):
    course = models.ForeignKey(Course, related_name="resources", on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    resource_type = models.CharField(max_length=100)
    url = models.URLField()
    estimated_minutes = models.PositiveIntegerField(default=20)


class Enrollment(TimestampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="enrollments", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="enrollments", on_delete=models.CASCADE)
    progress = models.FloatField(default=0)
    average_score = models.FloatField(default=0)
    engagement_score = models.FloatField(default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ("student", "course")


class StudentProfile(TimestampedModel):
    student = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="student_profile", on_delete=models.CASCADE)
    target_score = models.FloatField(default=80)
    preferred_subjects = models.JSONField(default=list)
    learning_style = models.CharField(max_length=120, default="blended")
    consented_to_analytics = models.BooleanField(default=True)
    anonymized_identifier = models.CharField(max_length=64, unique=True)


class ActivityEvent(TimestampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="activity_events", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="activity_events", on_delete=models.CASCADE)
    event_type = models.CharField(max_length=100)
    duration_seconds = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    score = models.FloatField(default=0)
    metadata = models.JSONField(default=dict, blank=True)
    event_time = models.DateTimeField()


class StudentMetricDaily(TimestampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="daily_metrics", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="daily_metrics", on_delete=models.CASCADE)
    metric_date = models.DateField()
    total_time_spent = models.FloatField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    assessment_score = models.FloatField(default=0)
    predicted_score = models.FloatField(default=0)
    cluster_label = models.CharField(max_length=60, default="steady")
    risk_level = models.CharField(max_length=50, default="low")

    class Meta:
        unique_together = ("student", "course", "metric_date")


class Alert(TimestampedModel):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="alerts", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="alerts", on_delete=models.CASCADE)
    severity = models.CharField(max_length=50)
    message = models.TextField()
    resolved = models.BooleanField(default=False)
    source = models.CharField(max_length=50, default="stream")
