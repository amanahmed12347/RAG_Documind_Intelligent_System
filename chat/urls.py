"""Question answering routes."""

from django.urls import path

from chat import views

urlpatterns = [
    path("ask", views.AskView.as_view(), name="ask"),
    path("ask/stream", views.AskStreamView.as_view(), name="ask-stream"),
]
