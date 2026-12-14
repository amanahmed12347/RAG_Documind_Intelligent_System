"""Document management API routes (trailing slash optional)."""

from django.urls import re_path

from documents import views

urlpatterns = [
    re_path(r"^/?$", views.DocumentListView.as_view(), name="document-list"),
    re_path(
        r"^/?(?P<document_id>[^/]+)/?$",
        views.DocumentDetailView.as_view(),
        name="document-detail",
    ),
]
