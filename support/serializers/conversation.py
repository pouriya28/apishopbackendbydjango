from rest_framework import serializers
from ..models import Conversation
from .message import MessageSerializer

class ConversationReadSerializer(serializers.ModelSerializer):
    # نمایش پیام‌های داخل این گفتگو به صورت تو در تو (Nested)
    messages = MessageSerializer(many=True, read_only=True)
    user_display = serializers.CharField(source='user.__str__', read_only=True)

    class Meta:
        model = Conversation
        fields = [
            'room_id', 
            'user_display', 
            'guest_name', 
            'is_active', 
            'created_at', 
            'messages'
        ]
        read_only_fields = ['room_id', 'created_at']


class ConversationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversation
        fields = ['guest_name'] # کاربر فقط نام مهمان را (اگر لاگین نیست) می‌فرستد

    def create(self, validated_data):
        # دریافت کاربر از context (که توسط View یا Consumer ارسال می‌شود)
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
            validated_data['guest_name'] = None # اگر لاگین بود، نام مهمان نیازی نیست
        return super().create(validated_data)