from django.urls import path

from app.access.adapter.inbound.django.access_views import (
    CsrfView,
    LoginView,
    LogoutView,
    MeView,
)
from app.access.adapter.inbound.django.password_reset_views import (
    PasswordResetConfirmView,
    PasswordResetView,
)
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path("csrf/", CsrfView.as_view(), name="access-csrf"),
    path("login/", LoginView.as_view(), name="access-login"),
    path("logout/", LogoutView.as_view(), name="access-logout"),
    path("me/", MeView.as_view(), name="access-me"),
    path(
        "password-reset/",
        PasswordResetView.as_view(request_password_reset=container.request_password_reset),
        name="access-password-reset",
    ),
    path(
        "password-reset/confirm/",
        PasswordResetConfirmView.as_view(confirm_password_reset=container.confirm_password_reset),
        name="access-password-reset-confirm",
    ),
]
