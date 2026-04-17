from django.urls import path

from .views import AdminDashboardView, CourseListView, PrivacyAnonymizeView, StreamIngestView, StudentDashboardView, TeacherDashboardView, UploadCSVView


urlpatterns = [
    path("courses/", CourseListView.as_view(), name="courses"),
    path("upload-csv/", UploadCSVView.as_view(), name="upload-csv"),
    path("dashboard/student/", StudentDashboardView.as_view(), name="student-dashboard"),
    path("dashboard/teacher/", TeacherDashboardView.as_view(), name="teacher-dashboard"),
    path("dashboard/admin/", AdminDashboardView.as_view(), name="admin-dashboard"),
    path("stream/ingest/", StreamIngestView.as_view(), name="stream-ingest"),
    path("privacy/anonymize/<int:student_id>/", PrivacyAnonymizeView.as_view(), name="privacy-anonymize"),
]
