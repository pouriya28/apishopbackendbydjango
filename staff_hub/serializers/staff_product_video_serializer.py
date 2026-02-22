# Products/serializers/staff_product_video_serializer.py
from rest_framework import serializers
from Products.models import ProductVideo


class StaffProductVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVideo
        fields = (
            "id",
            "product",
            "title",
            "video_url",
            "is_active",
            "order",
        )
        read_only_fields = ("id",)