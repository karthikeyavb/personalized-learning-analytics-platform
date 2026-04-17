from django.urls import path

from .views import RecommendationListView, RecommendationRefreshView


urlpatterns = [
    path("", RecommendationListView.as_view(), name="recommendation-list"),
    path("refresh/", RecommendationRefreshView.as_view(), name="recommendation-refresh-self"),
    path("refresh/<int:student_id>/", RecommendationRefreshView.as_view(), name="recommendation-refresh"),
]
