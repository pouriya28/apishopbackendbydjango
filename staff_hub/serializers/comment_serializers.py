from rest_framework import serializers
from comments.models import Comment

class StaffCommentSerializer(serializers.ModelSerializer):
    """
    پنل استاف: فقط نمایش اطلاعات + تایید/حذف
    هیچ فیلدی قابل ویرایش نیست
    """
    user_display = serializers.StringRelatedField(source="user", read_only=True)
    product_name = serializers.ReadOnlyField(source="product.title")

    class Meta:
        model = Comment
        fields = [
            "id", "product", "product_name",
            "user_display", "guest_name",
            "text", "rating", "is_approved",
            "ip_address", "created_at", "parent",
        ]
        # همه فیلدها read_only هستند - ویرایش ممنوع
        read_only_fields = fields