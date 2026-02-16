# comment/models.py
import uuid

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from Products.models import Product


class Comment(models.Model):
    # استفاده از UUID برای امنیت بیشتر (غیرقابل حدس زدن)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # اگر کاربر لاگین بود، به او وصل می‌شود؛ اگر نه، null می‌ماند (برای مهمان)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,  # در صورت حذف کاربر، نظر باقی می‌ماند (امن‌تر برای دیتای فروشگاه)
        related_name="comments",
        verbose_name="کاربر",
        null=True,
        blank=True,
    )

    # فیلدها برای کاربر مهمان
    guest_name = models.CharField(
        max_length=100, null=True, blank=True, verbose_name="نام مهمان"
    )
    guest_email = models.EmailField(null=True, blank=True, verbose_name="ایمیل مهمان")

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="comments", verbose_name="محصول"
    )
    text = models.TextField(verbose_name="متن نظر")

    # فیلد امنیتی برای جلوگیری از اسپم و سوءاستفاده
    ip_address = models.GenericIPAddressField(
        null=True, blank=True, verbose_name="آدرس IP"
    )

    is_approved = models.BooleanField(default=False, verbose_name="تایید شده")

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        verbose_name="پاسخ به",
    )

    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ],  # اعتبارسنجی دقیق‌تر در سطح دیتابیس
        verbose_name="امتیاز",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ثبت")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "نظر"
        verbose_name_plural = "نظرات"
        ordering = ["-created_at"]
        # اضافه کردن ایندکس برای سرعت بالاتر در جستجو (به‌خصوص برای ادمین)
        indexes = [
            models.Index(fields=["created_at", "is_approved"]),
        ]

    def __str__(self):
        name = self.user.get_full_name() if self.user else (self.guest_name or "مهمان")
        return f"{name} برای {self.product.name}"

    @property
    def display_name(self):
        """نمایش نام مناسب در فرانت‌اِند"""
        if self.user:       
            return (
            self.user.username
            or self.user.email
            or self.user.phone
            or f"کاربر #{self.user.id}"
        )
        return self.guest_name or "کاربر ناشناس"
