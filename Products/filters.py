import django_filters
from .models import Product

class ProductFilter(django_filters.FilterSet):
    # ۱. فیلتر بازه قیمتی (صحیح است)
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    
    # ۲. اصلاح فیلتر دسته‌بندی
    # نام متغیر را category__slug بگذارید تا مستقیماً با URL فرانت‌اِند ست شود
    category__slug = django_filters.CharFilter(field_name="category__slug", lookup_expr='exact')

    class Meta:
        model = Product
        fields = {
            'available': ['exact'],
            # اگر می‌خواهید بر اساس برند هم فیلتر کنید، اینجا اضافه کنید:
            # 'brand': ['exact'], 
        }