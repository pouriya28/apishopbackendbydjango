#Products/serializers/Productserializers
from rest_framework import serializers
from Products.models import Product
class ProductSerializer(serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Product
        fields = (
            'id', 'name', 'slug', 'slug_fa', 'description', 
            'price', 'stock', 'available', 'is_special', 
            'discount_percentage', 'final_price', 'cover_image_url',
            'created_at', 'updated_at', 'category' # دیگر فیلدها
        )
    def get_cover_image_url(self, obj):

        request = self.context.get('request')

        if obj.cover_image and obj.cover_image.image:
                # از request برای ساختن لینک کامل (Full URL) استفاده می‌کنیم
            return request.build_absolute_uri(obj.cover_image.image.url)
                
        return None