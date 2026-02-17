# comment/serializers/client.py
from rest_framework import serializers

from ..models import Comment
from .base import BaseCommentSerializer


class CommentSerializer(serializers.ModelSerializer):
    """نمایش لیست نظرات در صفحه محصول"""

    display_name = serializers.ReadOnlyField()
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id",
            "product",
            "text",
            "rating",
            "parent",
            "display_name",
            "created_at",
            "replies",
        ]
        read_only_fields = ["id", "created_at", "display_name"]

    def get_replies(self, obj):
        # فقط پاسخ‌های تایید شده را نشان بده
        approved_replies = obj.replies.filter(is_approved=True)
        return CommentSerializer(approved_replies, many=True).data


class CommentCreateSerializer(BaseCommentSerializer):
    """ثبت نظر جدید توسط کاربر"""

    class Meta:
        model = Comment
        fields = ["product", "text", "rating", "parent", "guest_name", "guest_email"]

    def validate(self, data):
        request = self.context.get("request")
        user = request.user
        
        if not user.is_authenticated:
            if not data.get("guest_name"):
                raise serializers.ValidationError(
                    {"guest_name": "نام برای کاربران مهمان الزامی است."}
                )
        else:
            data.pop("guest_name", None)
            data.pop("guest_email", None)

        # جلوگیری از تو در تو شدن بیش از حد
        parent = data.get("parent")
        if parent and parent.parent:
            raise serializers.ValidationError(
                {"parent": "امکان ثبت پاسخ برای یک پاسخ دیگر وجود ندارد."}
            )

        return data

    def create(self, validated_data):
        request = self.context.get("request")
        validated_data["ip_address"] = self.get_client_ip(request)
        if request.user.is_authenticated:
            validated_data["user"] = request.user
        return super().create(validated_data)
