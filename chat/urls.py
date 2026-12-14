"""Question answering routes (trailing slash optional)."""

from django.urls import re_path

from chat import views

urlpatterns = [
    re_path(r"^ask/?$", views.AskView.as_view(), name="ask"),
    re_path(r"^ask/stream/?$", views.AskStreamView.as_view(), name="ask-stream"),
]
