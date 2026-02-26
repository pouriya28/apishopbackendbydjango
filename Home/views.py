from django.shortcuts import render
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from Products.models import Product
from Products.serializers.ProductSerializer import ProductSerializer


# Create your views here.
class SpecialProductViewSet(GenericViewSet):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """بازگرداندن فقط محصولات ویژه."""
        return Product.objects.filter(is_special=True, available=True)

    def list(self, request: Request) -> Response:
        queryset = self.get_queryset()
        serializer = self.get_serializer(
            queryset, many=True, context={"request": request}
        )
        # سریالایز کردن مجموعه داده‌ها

        return Response(serializer.data)

class HighestDiscountProductViewSet(GenericViewSet):
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        """بازگرداندن محصولاتی که بیشترین درصد تخفیف را دارند."""
        return Product.objects.filter(available=True).order_by("-discount_percentage")[:10]

    def list(self, request: Request) -> Response:
        queryset = self.get_queryset()
        serializer = self.get_serializer(
            queryset, many=True, context={"request": request}
        )
        return Response(serializer.data)