# comments/serializers/admin
from rest_framework import serializers

from ..models import Comment


class CommentAdminSerializer(serializers.ModelSerializer):
    """سریالایزر کامل مخصوص پنل مدیریت"""

    user_detail = serializers.StringRelatedField(source="user", read_only=True)
    product_name = serializers.ReadOnlyField(source="product.title")

    class Meta:
        model = Comment
        fields = "__all__"
        read_only_fields = ["id", "ip_address", "created_at"]
