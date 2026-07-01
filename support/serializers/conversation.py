# serializers/conversation.py
from rest_framework import serializers
from ..models import Conversation
from .message import MessageSerializer

class ConversationReadSerializer(serializers.ModelSerializer):
    """
    سریالایزر برای خواندن اطلاعات کامل گفتگو به همراه تاریخچه پیام‌ها
    """
    # نمایش پیام‌ها به صورت تو در تو
    messages = MessageSerializer(many=True, read_only=True)
    
    # متدی برای نمایش هویت کاربر (ایمیل یا شماره موبایل) یا نام مهمان
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'room_id', 
            'customer_name', 
            'is_active', 
            'created_at', 
            'messages'
        ]
        read_only_fields = ['room_id', 'created_at']

    def get_customer_name(self, obj):
        # اگر کاربر لاگین بود، از متد __str__ مدل یوزر استفاده می‌کنیم
        if obj.user:
            return str(obj.user)
        # در غیر این صورت، نامی که مهمان وارد کرده را نشان می‌دهیم
        return obj.guest_name or "مهمان ناشناس"


class ConversationCreateSerializer(serializers.ModelSerializer):
    """
    سریالایزر برای شروع یک گفتگوی جدید توسط کاربر یا مهمان
    """
    class Meta:
        model = Conversation
        fields = ['guest_name', 'room_id']
        # room_id را در خروجی می‌دهیم تا فرانت‌اِند بداند به کدام آدرس وب‌ساکت وصل شود
        read_only_fields = ['room_id']

    def validate(self, attrs):
        request = self.context.get('request')
        user = request.user if request else None
        # اگر کاربر لاگین نیست، حتماً باید یک نام برای خودش وارد کند
        if not (user and user.is_authenticated)and not attrs.get('guest_name'):
            raise serializers.ValidationError(
                {"guest_name": "لطفاً نام خود را جهت شروع گفتگو وارد کنید."}
            )
        return attrs

    def create(self, validated_data):
        request = self.context.get('request')
        user = request.user if request else None
        # اگر کاربر احراز هویت شده بود، گفتگو را به اکانت او متصل می‌کنیم
        if user and user.is_authenticated:
            validated_data['user'] = request.user
            # نام مهمان برای کاربران ثبت‌نامی نیازی نیست
            validated_data['guest_name'] = None
            
        return super().create(validated_data)