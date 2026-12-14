"""Conversation API routes."""

from django.urls import path

from conversations import views

urlpatterns = [
    path("", views.ConversationListView.as_view(), name="conversation-list"),
    path("<str:conversation_id>", views.ConversationDetailView.as_view(), name="conversation-detail"),
]
