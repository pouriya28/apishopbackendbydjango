# staff_hub/views/staff_product_image_viewset.py
from rest_framework import viewsets
from Products.models import ProductImage
from staff_hub.serializers.staff_product_image_serializer import StaffProductImageSerializer
from staff_hub.permissions import IsStaffUser
from staff_hub.pagination import StaffPagination


class StaffProductImageViewSet(viewsets.ModelViewSet):
    """
    مدیریت تصاویر محصولات برای استاف
    """
    serializer_class = StaffProductImageSerializer
    permission_classes = [IsStaffUser]
    pagination_class = StaffPagination

    def get_queryset(self):
        queryset = ProductImage.objects.select_related("product").all()

        product_id = self.request.query_params.get("product")
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        return queryset.order_by("order")

    def perform_create(self, serializer):
        instance = serializer.save()

        # اگر تصویر اصلی شد، بقیه را غیر اصلی کن
        if instance.is_main:
            ProductImage.objects.filter(
                product=instance.product
            ).exclude(pk=instance.pk).update(is_main=False)