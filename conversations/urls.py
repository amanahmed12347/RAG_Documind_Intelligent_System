"""Conversation API routes (trailing slash optional)."""

from django.urls import re_path

from conversations import views

urlpatterns = [
    re_path(r"^/?$", views.ConversationListView.as_view(), name="conversation-list"),
    re_path(
        r"^/?(?P<conversation_id>[^/]+)/?$",
        views.ConversationDetailView.as_view(),
        name="conversation-detail",
    ),
]
