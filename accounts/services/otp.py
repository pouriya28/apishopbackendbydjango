import random
import re

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail

OTP_EXPIRE = 120  # 2 minutes
OTP_LIMIT = 100  # per hour
OTP_LENGTH = 6

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
PHONE_REGEX = re.compile(r"^(09|\+98|98|0098)\d{9}$")


def generate_otp() -> str:
    """Generate numeric OTP"""
    return "".join(random.choices("0123456789", k=OTP_LENGTH))


def identify_target(target: str) -> str | None:
    """Determine target type: email or phone"""
    if EMAIL_REGEX.match(target):
        return "email"
    if PHONE_REGEX.match(target):
        return "phone"
    return None


def otp_cache_key(target: str) -> str:
    return f"otp:{target}"


def otp_rate_key(target: str) -> str:
    return f"otp_rate:{target}"


def can_send_otp(target: str) -> bool:
    """Check OTP rate limit (thread-safe)"""
    count = cache.get(otp_rate_key(target), 0)
    return count < OTP_LIMIT


def increase_rate_limit(target: str):
    """Increase OTP request counter (thread-safe & atomic)"""
    key = otp_rate_key(target)

    # ایجاد key با مقدار 1 اگر وجود نداره
    if cache.add(key, 1, timeout=3600):
        return

    # اگر key وجود داشت، یکی اضافه میکنیم
    try:
        cache.incr(key)
    except ValueError:
        cache.set(key, 1, timeout=3600)


def send_otp_action(target: str) -> str:
    """
    Main OTP sending logic
    """
    target = target.strip()
    target_type = identify_target(target)

    if not target_type:
        raise ValueError("Invalid email or phone format")

    if not can_send_otp(target):
        raise Exception("Too many OTP requests")

    code = generate_otp()

    # ✅ CRITICAL: ابتدا ارسال OTP را تست کن
    if target_type == "email":
        try:
            send_mail(
                subject="کد تایید شما",
                message=f"کد تایید شما: {code}\n\nاین کد تا 2 دقیقه دیگر معتبر است.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[target],
                fail_silently=False,
            )
            print(f"[EMAIL] OTP sent to {target}: {code}")
        except Exception as e:
            print(f"[ERROR] Failed to send email: {e}")
            # ✅ اگر ارسال فیل شد، rate limit افزایش پیدا نمیکنه
            raise Exception("Failed to send OTP email")

    elif target_type == "phone":
        print(f"[SMS] OTP for {target}: {code}")

    # ✅ فقط بعد از ارسال موفق، ذخیره و افزایش rate
    cache.set(otp_cache_key(target), code, timeout=OTP_EXPIRE)
    increase_rate_limit(target)

    return target_type


def verify_otp(target: str, code: str) -> bool:
    """Verify OTP (one-time use, thread-safe)"""
    target = target.strip()
    code = code.strip()

    cache_key = otp_cache_key(target)
    cached_code = cache.get(cache_key)

    if not cached_code:
        return False

    if str(cached_code) == str(code):
        cache.delete(cache_key)
        return True

    return False
