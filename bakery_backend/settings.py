"""
Django settings for bakery_backend project.
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-!q%e7r=odtc%&poex%(t23ckkic6kb+br=@je2kyfgngi#k=lk"

DEBUG = True

# ✅ Development میں localhost قبول کن
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "*.localhost", "0.0.0.0"]

INSTALLED_APPS = [
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    'channels',
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "drf_spectacular",
    "accounts.apps.AccountsConfig",
    "django_filters",
    'django.contrib.postgres',
    "Home",
    "Dashboard",
    "Products",
    "Cart",
    "Order",
    "Payments",
    "comments",
    "staff_hub",
    "support",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "bakery_backend.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

#WSGI_APPLICATION = "bakery_backend.wsgi.application"
ASGI_APPLICATION = 'bakery_backend.asgi.application'
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST"),
        "PORT": os.getenv("DB_PORT"),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Tehran"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
SITE_URL = 'http://localhost:8000'
AUTH_USER_MODEL = "accounts.User"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ✅ CORS درست تنظیم کن
CORS_ALLOW_CREDENTIALS = True  # ✅ اهم: cookies فرستاده شوند
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",  # آدرس فرانت‌اند شما (مثلا React/Next.js)
    "http://127.0.0.1:5173",
]


REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication", # ✅ اضافه شد برای پشتیبانی از هدر
        "accounts.authenticate.CookieJWTAuthentication",            # ✅ برای پشتیبانی از کوکی
    ),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

# ✅ Redis برای cache (OTP)
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}

# ✅ JWT تنظیمات
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),  # ✅ 5 دقیقه
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "ALGORITHM": "HS256",
    "SIGNING_KEY": SECRET_KEY,
    # تنظیمات اختصاصی برای کوکی‌ها
    "AUTH_COOKIE": "access_token",  # نام کوکی اکسس
    "AUTH_COOKIE_REFRESH": "refresh_token",  # نام کوکی رفرش
    "AUTH_COOKIE_SECURE": False,  # در حالت Production باید True باشد (HTTPS)
    "AUTH_COOKIE_HTTP_ONLY": True,  # جلوگیری از دسترسی JS (ضد XSS)
    "AUTH_COOKIE_PATH": "/",  # در دسترس بودن در تمام مسیرها
    "AUTH_COOKIE_SAMESITE": "Lax",  # جلوگیری از حملات CSRF
}
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [('127.0.0.1', 6379)],
        },
    },
}
# ✅ Email (Console backend برای development)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = os.getenv("EMAIL_PORT", 587)
EMAIL_USE_TLS = bool(os.getenv("EMAIL_USE_TLS", True))
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", "noreply@bakery.com")

SPECTACULAR_SETTINGS = {
    "TITLE": "Bakery API",
    "DESCRIPTION": "Your project description",
    "VERSION": "0.0.1",
    "SERVE_INCLUDE_SCHEMA": False,
}


ZARINPAL_MERCHANT_ID = os.getenv("ZARINPAL_MERCHANT_ID")
ZARINPAL_REQUEST_URL = os.getenv("ZARINPAL_REQUEST_URL")
ZARINPAL_VERIFY_URL = os.getenv("ZARINPAL_VERIFY_URL")
ZARINPAL_START_PAY_URL = os.getenv("ZARINPAL_START_PAY_URL")
USE_X_FORWARDED_HOST = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')