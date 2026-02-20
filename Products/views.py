# Products/views.py
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Product
from .pagination import ProductPagination
from .serializers.ProductSerializer import ProductSerializer
from .serializers.ProductImageSerializer import ProductImageSerializer


class ProductViewSet(ReadOnlyModelViewSet):
    queryset = Product.objects.filter(available=True)
    serializer_class = ProductSerializer
    pagination_class = ProductPagination
    permission_classes = [AllowAny]

    @action(detail=True, methods=["get"], url_path="images")
    def images(self, request, pk=None):
        """GET /api/products/{id}/images/ — گالری تصاویر یک محصول"""
        product = self.get_object()
        images = product.gallery_images.all().order_by("order")
        serializer = ProductImageSerializer(
            images, many=True, context={"request": request}
        )
        return Response(serializer.data)