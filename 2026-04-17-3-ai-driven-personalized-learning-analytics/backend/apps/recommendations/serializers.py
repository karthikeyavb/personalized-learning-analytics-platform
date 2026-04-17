from rest_framework import serializers

from .models import Recommendation


class RecommendationSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)

    class Meta:
        model = Recommendation
        fields = ("id", "course", "course_title", "reason", "score", "path_stage", "generated_at")
