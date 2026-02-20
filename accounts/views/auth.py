import logging
import uuid

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.serializers.auth import RequestOTPSerializer, VerifyOTPSerializer
from accounts.services.otp import send_otp_action, verify_otp

User = get_user_model()
logger = logging.getLogger(__name__)


def set_auth_cookies(response, refresh_token):
    """
    تابع کمکی برای ست کردن امن کوکی‌های اکسس و رفرش بر اساس تنظیمات پروژه
    """
    access_token = str(refresh_token.access_token)

    # تنظیمات امنیتی مشترک
    cookie_settings = {
        "httponly": settings.SIMPLE_JWT.get("AUTH_COOKIE_HTTP_ONLY", True),
        "secure": settings.SIMPLE_JWT.get(
            "AUTH_COOKIE_SECURE", False
        ),  # در پروادکشن True
        "samesite": settings.SIMPLE_JWT.get("AUTH_COOKIE_SAMESITE", "Lax"),
        "path": settings.SIMPLE_JWT.get("AUTH_COOKIE_PATH", "/"),
    }

    # ست کردن Access Token
    response.set_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE"],
        value=access_token,
        max_age=settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds(),
        **cookie_settings,
    )

    # ست کردن Refresh Token
    response.set_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"],
        value=str(refresh_token),
        max_age=settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds(),
        **cookie_settings,
    )
    return response


def generate_username():
    """تولید یوزرنیم منحصربه‌فرد"""
    return f"user_{uuid.uuid4().hex[:8]}"


class RequestOTPView(APIView):
    """درخواست کد تایید (OTP)"""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RequestOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target = serializer.validated_data.get(
            "email"
        ) or serializer.validated_data.get("phone")

        try:
            send_otp_action(target)
            return Response({"detail": "کد تایید ارسال شد."}, status=status.HTTP_200_OK)
        except Exception as exc:
            logger.error(f"OTP sending failed for {target}: {exc}")
            return Response(
                {"detail": "خطا در ارسال کد. لطفا کمی بعد تلاش کنید."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )


class VerifyOTPView(APIView):
    """تایید کد و ورود کاربر"""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        target = serializer.validated_data.get(
            "email"
        ) or serializer.validated_data.get("phone")
        code = serializer.validated_data["code"]

        if not verify_otp(target, code):
            return Response(
                {"detail": "کد نامعتبر یا منقضی شده است."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                lookup = {"email": target} if "@" in target else {"phone": target}
                user, created = User.objects.get_or_create(**lookup)

                if created:
                    user.username = generate_username()
                    user.save(update_fields=["username"])
        except IntegrityError:
            return Response(
                {"detail": "خطا در ایجاد حساب کاربری."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        if user.is_staff or user.is_superuser:
            return Response(
                {"detail": "ورود ادمین با OTP مجاز نیست."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # تولید توکن‌ها و ست کردن در پاسخ
        refresh = RefreshToken.for_user(user)
        response = Response(
            {
                "message": "ورود موفقیت‌آمیز بود.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "phone": user.phone,
                },
            },
            status=status.HTTP_200_OK,
        )

        return set_auth_cookies(response, refresh)


class RefreshTokenView(APIView):
    """تمدید توکن اکسس با استفاده از توکن رفرش در کوکی"""

    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"])

        if not refresh_token:
            return Response(
                {"detail": "توکن بازیابی یافت نشد."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            # ایجاد رفرش توکن جدید (Rotation برای امنیت بیشتر)
            refresh = RefreshToken(refresh_token)
            user_id = refresh[settings.SIMPLE_JWT["USER_ID_CLAIM"]]
            user = User.objects.get(id=user_id)

            # باطل کردن توکن قبلی و ایجاد جفت جدید
            refresh.blacklist()
            new_refresh = RefreshToken.for_user(user)

            response = Response(
                {"message": "توکن با موفقیت تمدید شد."}, status=status.HTTP_200_OK
            )
            return set_auth_cookies(response, new_refresh)
        except (TokenError, User.DoesNotExist):
            return Response(
                {"detail": "توکن نامعتبر یا منقضی شده است."},
                status=status.HTTP_401_UNAUTHORIZED,
            )


class LogoutView(APIView):
    """خروج و حذف کوکی‌ها"""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"])

        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass

        response = Response(
            {"detail": "با موفقیت خارج شدید."}, status=status.HTTP_200_OK
        )

        # حذف هر دو کوکی
        response.delete_cookie(
            settings.SIMPLE_JWT["AUTH_COOKIE"],
            path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
        )
        response.delete_cookie(
            settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"],
            path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
        )

        return response


class MeView(APIView):
    """اطلاعات پروفایل کاربر جاری"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "phone": user.phone,
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
                
                "created_at": user.created_at if hasattr(user, "created_at") else None,
            },
            status=status.HTTP_200_OK,
        )
