"""Root URL configuration."""

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from config import views
from config import schema  # noqa: F401  (registers the JWT OpenAPI scheme)
from documents import views as document_views

urlpatterns = [
    path("", views.index, name="index"),
    path("index.html", views.index, name="index-html"),
    path("favicon.ico", views.favicon, name="favicon"),
    path("api/auth/", include("accounts.urls")),
    path("upload", document_views.UploadView.as_view(), name="upload"),
    path("upload/multi", document_views.MultiUploadView.as_view(), name="upload-multi"),
    path("api/documents", include("documents.urls")),
    path("api/conversations", include("conversations.urls")),
    path("actuator/health", views.health, name="health"),
    path("v3/api-docs/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "swagger-ui/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "swagger-ui/index.html",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui-index",
    ),
    path("", include("chat.urls")),
]
