"""Account API routes (trailing slash optional)."""

from django.urls import re_path

from accounts import views

urlpatterns = [
    re_path(r"^signup/?$", views.SignupView.as_view(), name="signup"),
    re_path(r"^login/?$", views.LoginView.as_view(), name="login"),
]
