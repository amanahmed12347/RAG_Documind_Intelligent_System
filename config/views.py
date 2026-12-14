"""Lightweight infrastructure endpoints and static entry points."""

from pathlib import Path

from django.conf import settings
from django.http import FileResponse, JsonResponse


def index(request):
    return FileResponse(
        open(Path(settings.BASE_DIR) / "static" / "index.html", "rb"),
        content_type="text/html",
    )


def favicon(request):
    return FileResponse(
        open(Path(settings.BASE_DIR) / "static" / "favicon.svg", "rb"),
        content_type="image/svg+xml",
    )


def health(request):
    return JsonResponse({"status": "UP"})
