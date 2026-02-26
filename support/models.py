import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Conversation(models.Model):
    # استفاده از UUID برای اینکه مهمان‌ها هم با یک لینک اختصاصی بتوانند چت را پیگیری کنند
    room_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, verbose_name="شناسه اتاق")
    
    # اگر کاربر لاگین باشد اینجا ذخیره می‌شود، اگر مهمان باشد این فیلد Null می‌ماند
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="کاربر")
    guest_name = models.CharField(max_length=100, null=True, blank=True, verbose_name="نام مهمان")
    
    is_active = models.BooleanField(default=True, verbose_name="فعال / باز")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاریخ ایجاد")

    class Meta:
        verbose_name = "گفتگو"
        verbose_name_plural = "گفتگوها"
        ordering = ['-created_at']

    def __str__(self):
        # اصلاح شد: استفاده از str(self.user) تا از متد عالی مدل خودتان استفاده شود
        user_display = "مهمان" if not self.user else str(self.user)
        return f"گفتگو {str(self.room_id)[:8]} - {user_display}"


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages", verbose_name="گفتگو")
    
    # فرستنده پیام. اگر Null باشد یعنی کاربر مهمان فرستاده است
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="فرستنده")
    
    # برای تشخیص سریع اینکه آیا این پیام را ادمین (پشتیبان) فرستاده یا کاربر
    is_staff_reply = models.BooleanField(default=False, verbose_name="پاسخ پشتیبان")
    
    text = models.TextField(verbose_name="متن پیام")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان ارسال")

    class Meta:
        verbose_name = "پیام"
        verbose_name_plural = "پیام‌ها"
        ordering = ['created_at'] # پیام‌ها باید از قدیمی به جدید مرتب شوند

    def __str__(self):
        # اصلاح شد: تبدیل UUID به string قبل از برش زدن
        return f"پیام در {str(self.conversation.room_id)[:8]}"