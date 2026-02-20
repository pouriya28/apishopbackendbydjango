# accounts/views/staff_auth.py
from django.contrib.auth import get_user_model
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .auth import set_auth_cookies

User = get_user_model()


class StaffLoginSerializer(serializers.Serializer):
    identifier = serializers.CharField()  # ایمیل یا یوزرنیم
    password = serializers.CharField(write_only=True)


class StaffLoginView(APIView):
    """
    ورود اختصاصی staff/superuser با ایمیل (یا یوزرنیم) + پسورد.
    کاربران عادی نمی‌توانند از این endpoint استفاده کنند.
    توکن‌ها مثل بقیه endpoint‌ها داخل HttpOnly Cookie ست می‌شوند.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = StaffLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        identifier = serializer.validated_data["identifier"].strip()
        password = serializer.validated_data["password"]

        # پیدا کردن یوزر با ایمیل یا یوزرنیم
        user = None
        if "@" in identifier:
            user = User.objects.filter(email=identifier).first()
        else:
            user = User.objects.filter(username=identifier).first()

        # بررسی یوزر و پسورد
        if not user or not user.check_password(password):
            return Response(
                {"detail": "ایمیل/یوزرنیم یا رمز عبور اشتباه است."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # فقط staff یا superuser مجاز است
        if not (user.is_staff or user.is_superuser):
            return Response(
                {"detail": "شما دسترسی به پنل مدیریت ندارید."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not user.is_active:
            return Response(
                {"detail": "حساب کاربری شما غیرفعال است."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # ساخت توکن و ست کردن کوکی (همان روش بقیه view‌ها)
        refresh = RefreshToken.for_user(user)
        response = Response(
            {
                "message": "ورود موفقیت‌آمیز.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser,
                },
            },
            status=status.HTTP_200_OK,
        )
        return set_auth_cookies(response, refresh)