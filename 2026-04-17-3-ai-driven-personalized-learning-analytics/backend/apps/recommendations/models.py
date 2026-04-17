from django.conf import settings
from django.db import models

from apps.analytics.models import Course


class Recommendation(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="recommendations", on_delete=models.CASCADE)
    course = models.ForeignKey(Course, related_name="recommendations", on_delete=models.CASCADE)
    reason = models.TextField()
    score = models.FloatField(default=0)
    path_stage = models.CharField(max_length=120, default="recommended")
    generated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "course")
