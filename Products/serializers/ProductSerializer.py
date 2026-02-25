#Products/serializers/Productserializers
from rest_framework import serializers
from Products.models import Product , Category
from Products.serializers.ProductVideoSerializers import ProductVideoSerializer
class ProductSerializer(serializers.ModelSerializer):
    cover_image_url = serializers.SerializerMethodField(read_only=True)
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), required=False, allow_null=True)
    videos = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Product
        read_only_fields = ('final_price', 'created_at', 'updated_at')
        fields = (
            'id', 'name', 'slug', 'slug_fa', 'description', 
            'price', 'stock', 'available', 'is_special', 
            'discount_percentage', 'final_price', 'cover_image_url',
            'created_at', 'updated_at', 'category' ,'videos'# دیگر فیلدها
        )
    def get_cover_image_url(self, obj):
        request = self.context.get('request')
        if obj.cover_image and obj.cover_image.image:
            url = obj.cover_image.image.url
            if request is not None:
                return request.build_absolute_uri(url)
            return url  # بازگرداندن مسیر نسبی اگر ریکوئست نبود
        return None
    def get_videos(self, obj):
        # فقط ویدیوهایی که فعال هستند را برمی‌گرداند
        active_videos = obj.videos.filter(is_active=True).order_by('order')
        return ProductVideoSerializer(active_videos, many=True, context=self.context).data    


    