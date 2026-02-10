# Products/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SpecialProductViewSet

# 1. ایجاد روتر
router = DefaultRouter()

# 2. ثبت ViewSet
# مسیر: /api/featured/
# 'featured' به عنوان پیشوند آدرس URL استفاده می شود.
router.register(r'featured', SpecialProductViewSet, basename='special-products') 

urlpatterns = [
    # افزودن تمام مسیرهای تولید شده توسط روتر
    path('', include(router.urls)),
]