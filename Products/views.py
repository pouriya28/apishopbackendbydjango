# Products/views.py
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet
from rest_framework import filters  # برای SearchFilter و OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend # برای فیلترهای اختصاصی

from .models import Product
from .pagination import ProductPagination
from .serializers.ProductSerializer import ProductSerializer
from .serializers.ProductImageSerializer import ProductImageSerializer
from .filters import ProductFilter

class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.filter(available=True)
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [AllowAny]
# ۲. تنظیم فیلترها
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = ProductFilter  # به جای filterset_fields از این استفاده می‌کنیم
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'created_at']
    @action(detail=True, methods=["get"], url_path="images")
    def images(self, request, pk=None):
        """GET /api/products/{id}/images/ — گالری تصاویر یک محصول"""
        product = self.get_object()
        images = product.gallery_images.all().order_by("order")
        serializer = ProductImageSerializer(
            images, many=True, context={"request": request}
        )
        return Response(serializer.data)