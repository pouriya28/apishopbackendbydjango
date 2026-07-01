#models.py
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from .validators import validate_chat_file, chat_upload_path
# دریافت مدل یوزر اختصاصی شما (که فیلد ایمیل یا موبایل دارد)
User = get_user_model()

class Conversation(models.Model):
    """
    مدل گفتگو: محفظه‌ای برای پیام‌ها که هم برای کاربران لاگین شده 
    و هم برای مهمان‌ها (با استفاده از UUID) کاربرد دارد.
    """
    room_id = models.UUIDField(
        default=uuid.uuid4, 
        editable=False, 
        unique=True, 
        verbose_name="شناسه اتاق"
    )
    
    # ارتباط با یوزر کاستوم شما (Null برای مهمان‌ها)
    user = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name="conversations",
        verbose_name="کاربر"
    )
    
    guest_name = models.CharField(
        max_length=100, 
        null=True, 
        blank=True, 
        verbose_name="نام مهمان"
    )
    
    is_active = models.BooleanField(
        default=True, 
        verbose_name="وضعیت فعال (باز)"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="تاریخ ایجاد"
    )

    class Meta:
        verbose_name = "گفتگو"
        verbose_name_plural = "گفتگوها"
        ordering = ['-created_at']

    def __str__(self):
        # استفاده از متد __str__ مدل یوزر شما برای نمایش درست هویت کاربر
        user_identity = str(self.user) if self.user else f"مهمان ({self.guest_name or 'ناشناس'})"
        return f"اتاق {str(self.room_id)[:8]} - {user_identity}"


class Message(models.Model):
    """
    مدل پیام: هر ردیف نشان‌دهنده یک پیام در یک گفتگوی خاص است.
    """
    MESSAGE_TYPES = (
        ('text', 'متن'),
        ('image', 'تصویر'),
        ('video', 'ویدیو'),
        ('file', 'فایل'),
    )
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name="messages", 
        verbose_name="گفتگو"
    )
    
    # فرستنده می‌تواند کاربر لاگین شده یا Null (مهمان) باشد
    sender = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        verbose_name="فرستنده"
    )
    
    # فیلد امنیتی برای تشخیص پاسخ‌های رسمی پشتیبان
    is_staff_reply = models.BooleanField(
        default=False, 
        verbose_name="پاسخ پشتیبان"
    )
    
    text = models.TextField(
        blank=True,
        null=True,
        verbose_name="متن پیام"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True, 
        verbose_name="زمان ارسال"
    )
    file = models.FileField(
        upload_to=chat_upload_path,
        validators=[validate_chat_file],
        null=True, 
        blank=True, 
        verbose_name="فایل ضمیمه"
    )
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='text', verbose_name="نوع پیام")

    class Meta:
        verbose_name = "پیام"
        verbose_name_plural = "پیام‌ها"
        ordering = ['created_at'] # ترتیب صعودی برای چت

    def __str__(self):
        # جلوگیری از خطا در برش UUID و نمایش هویت فرستنده
        sender_label = "پشتیبان" if self.is_staff_reply else "کاربر"
        return f"پیام {sender_label} در اتاق {str(self.conversation.room_id)[:8]}"