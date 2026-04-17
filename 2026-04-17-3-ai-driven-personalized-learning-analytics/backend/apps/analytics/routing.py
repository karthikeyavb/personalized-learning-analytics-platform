from django.urls import re_path

from .consumers import DashboardConsumer


websocket_urlpatterns = [
    re_path(r"ws/updates/$", DashboardConsumer.as_asgi()),
]
