from django.conf import settings
from rest_framework import exceptions
from rest_framework.authentication import CSRFCheck
from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    """
    سفارشی‌سازی احراز هویت برای خواندن توکن از کوکی به جای هدر.
    """

    def authenticate(self, request):
        # استخراج اکسس توکن از کوکی
        raw_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE"]) or None

        if raw_token is None:
            return None

        validated_token = self.get_validated_token(raw_token)

        # اختیاری: بررسی CSRF برای امنیت بیشتر در متدهای ناامن (POST, PUT, etc)
        # self.enforce_csrf(request)

        return self.get_user(validated_token), validated_token

    # def enforce_csrf(self, request):
    #     """بررسی دستی CSRF در صورتی که نیاز به امنیت دوچندان دارید"""
    #     check = CSRFCheck(request)
    #     reason = check.process_view(request, None, (), {})
    #     if reason:
    #         raise exceptions.PermissionDenied(f'CSRF Failed: {reason}')
