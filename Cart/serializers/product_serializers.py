from rest_framework import serializers

from Products.models import Product


class ProductSummarySerializer(serializers.ModelSerializer):
    """نمایش خلاصه محصول در سبد خرید"""

    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "slug",
            "stock",
            "available",
            "discount_percentage",
            "final_price",
            "cover_image_url",
        )
        read_only_fields = fields

    def get_cover_image_url(self, obj):
        request = self.context.get("request")
        image = getattr(getattr(obj, "cover_image", None), "image", None)

        if image:
            if request:
                return request.build_absolute_uri(image.url)
            return image.url

        return None
