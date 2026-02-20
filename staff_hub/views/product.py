from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from Products.models import Product
from Products.serializers import ProductSerializer
from staff_hub.permissions import IsStaffUser
from staff_hub.pagination import StaffPagination

class StaffProductViewSet(viewsets.ModelViewSet):
    """
    CRUD کامل محصولات برای کارمندان
    """
    queryset = Product.objects.all().order_by("-created_at")
    serializer_class = ProductSerializer
    permission_classes = [IsStaffUser]
    pagination_class = StaffPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["available", "is_special", "category"]
    search_fields = ["name", "slug"]
    ordering_fields = ["created_at", "price", "stock"]