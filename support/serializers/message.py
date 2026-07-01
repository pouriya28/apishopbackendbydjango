# serializers/message.py
from rest_framework import serializers
from ..models import Message
from django.conf import settings
class MessageSerializer(serializers.ModelSerializer):
    """
    سریالایزر پیام‌ها با مدیریت هوشمند فرستنده (کاربر، مهمان یا پشتیبان)
    """
    # نمایش نام فرستنده به صورت داینامیک
    sender_display = serializers.SerializerMethodField()
    
    # فیلد کمکی برای فرانت‌اِند جهت رنگ‌بندی یا چیدمان پیام‌ها (راست/چپ)
    sender_type = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    class Meta:
        model = Message
        fields = [
                    'id', 
                    'text', 
                    'file',           # برای آپلود
                    'file_url',       # برای نمایش
                    'message_type', 
                    'sender_display', 
                    'sender_type',
                    'is_staff_reply', 
                    'created_at'
                ]
        read_only_fields = ['id', 'is_staff_reply', 'created_at', 'sender_display', 'sender_type', 'file_url']

    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url  # فقط path نسبی
        return None

    def get_sender_display(self, obj):
        # 1. اگر پاسخ پشتیبان باشد
        if obj.is_staff_reply:
            return "پشتیبان"  # یا می‌توانید نام کاربری پشتیبان را نمایش دهید اگر در مدل ذخیره شده باشد
        
        # 2. اگر کاربر لاگین شده باشد (استفاده از متد __str__ مدل یوزر شما)
        if obj.sender:
            return str(obj.sender)
        
        # 3. اگر کاربر مهمان باشد
        return obj.conversation.guest_name or "مهمان"

    def get_sender_type(self, obj):
        # کمک به فرانت‌اِند: تشخیص سریع نوع فرستنده بدون پردازش متن
        if obj.is_staff_reply:
            return "staff"
        if obj.sender:
            return "customer"
        return "guest"

    def validate(self, attrs):
        text= attrs.get('text', '').strip()
        file= attrs.get('file')
        if not text and not file:
            raise serializers.ValidationError("پیام نمی‌تواند خالی باشد. لطفاً متن یا فایل ارسال کنید.")
        if text and len(text) > 1500:
            raise serializers.ValidationError("متن پیام بیش از حد طولانی است (حداکثر ۱۵۰۰ کاراکتر).")
        return attrs