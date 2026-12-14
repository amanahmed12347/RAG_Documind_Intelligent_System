"""Root URL configuration."""

from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from config import views

urlpatterns = [
    path("api/auth/", include("accounts.urls")),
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
]
