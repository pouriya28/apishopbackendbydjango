from Products.models import Category
from rest_framework import serializers
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'slug_fa']
        read_only_fields = ['slug', 'slug_fa']