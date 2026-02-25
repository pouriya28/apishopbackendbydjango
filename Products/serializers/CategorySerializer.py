# serializers.py
from rest_framework import serializers
from Products.models import Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug'] # slug برای فیلتر کردن در URL استفاده می‌شود