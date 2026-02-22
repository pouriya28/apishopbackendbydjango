import django_filters
from .models import Product

class ProductFilter(django_filters.FilterSet):
    # فیلترهای اختصاصی (مثلاً بازه قیمتی)
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    
    # فیلتر برای دسته بندی بر اساس Slug یا ID
    category = django_filters.CharFilter(field_name="category__slug")

    class Meta:
        model = Product
        # اینجا فیلدهایی که فیلتر ساده (Exact) می‌خواهند را لیست کن
        fields = {
            
            'available': ['exact'],
        }