from rest_framework import serializers
from Products.models import ProductVideo

class ProductVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductVideo
        fields = (
            "id",
            "title",
            "video_url",
            "order",
        )