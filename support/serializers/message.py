from rest_framework import serializers
from ..models import Message

class MessageSerializer(serializers.ModelSerializer):
    # نمایش نام فرستنده به جای ID برای خوانایی بهتر
    sender_display = serializers.CharField(source='sender.__str__', read_only=True)

    class Meta:
        model = Message
        fields = [
            'id', 
            'text', 
            'sender_display', 
            'is_staff_reply', 
            'created_at'
        ]
        read_only_fields = ['id', 'is_staff_reply', 'created_at']

    def validate_text(self, value):
        if not value.strip():
            raise serializers.ValidationError("متن پیام نمی‌تواند خالی باشد.")
        return value