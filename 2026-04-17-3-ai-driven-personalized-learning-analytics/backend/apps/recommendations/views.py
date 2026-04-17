import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics.models import Course

from .models import Recommendation
from .serializers import RecommendationSerializer


User = get_user_model()


class RecommendationRefreshView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, student_id=None):
        target_student_id = student_id or request.user.id
        if request.user.role == "student" and target_student_id != request.user.id:
            return Response({"detail": "Students can only refresh their own recommendations."}, status=status.HTTP_403_FORBIDDEN)

        response = requests.post(f"{settings.ML_SERVICE_URL}/recommendations/{target_student_id}", timeout=20)
        response.raise_for_status()
        recommendations = response.json()["recommendations"]
        student = User.objects.get(id=target_student_id)
        saved = []
        for item in recommendations:
            course = Course.objects.get(id=item["course_id"])
            rec, _ = Recommendation.objects.update_or_create(
                student=student,
                course=course,
                defaults={
                    "reason": item["reason"],
                    "score": item["score"],
                    "path_stage": item["path_stage"],
                },
            )
            saved.append(rec)
        return Response({"recommendations": RecommendationSerializer(saved, many=True).data})


class RecommendationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = Recommendation.objects.filter(student=request.user).select_related("course").order_by("-score")
        return Response(RecommendationSerializer(queryset, many=True).data)
