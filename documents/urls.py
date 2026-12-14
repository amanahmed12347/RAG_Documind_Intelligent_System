"""Document management API routes."""

from django.urls import path

from documents import views

urlpatterns = [
    path("", views.DocumentListView.as_view(), name="document-list"),
    path("<str:document_id>", views.DocumentDetailView.as_view(), name="document-detail"),
]
