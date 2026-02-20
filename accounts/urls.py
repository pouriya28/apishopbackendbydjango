from django.urls import path

from .views import (
    LogoutView,
    MeView,
    RefreshTokenView,
    RequestOTPView,
    VerifyOTPView,
    StaffLoginView,
)


urlpatterns = [
    path("request-otp/", RequestOTPView.as_view(), name="auth-request-otp"),
    path("verify-otp/", VerifyOTPView.as_view(), name="auth-verify-otp"),
    path("refresh/", RefreshTokenView.as_view(), name="auth-refresh"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("staff/login/", StaffLoginView.as_view(), name="auth-staff-login"),
]
