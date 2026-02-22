# Products/serializers/staff_product_image_serializer.py
from rest_framework import serializers
from Products.models import ProductImage


class StaffProductImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ProductImage
        fields = (
            "id",
            "product",
            "image",
            "image_url",
            "caption",
            "is_main",
            "order",
        )
        read_only_fields = ("id",)

    def get_image_url(self, obj):
        request = self.context.get("request")
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None