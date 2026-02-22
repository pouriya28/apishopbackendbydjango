# staff_hub/views/staff_product_video_viewset.py
from rest_framework import viewsets
from Products.models import ProductVideo
from staff_hub.serializers.staff_product_video_serializer import StaffProductVideoSerializer
from staff_hub.permissions import IsStaffUser
from staff_hub.pagination import StaffPagination


class StaffProductVideoViewSet(viewsets.ModelViewSet):
    """
    مدیریت ویدیوهای محصولات برای استاف
    """
    serializer_class = StaffProductVideoSerializer
    permission_classes = [IsStaffUser]
    pagination_class = StaffPagination

    def get_queryset(self):
        queryset = ProductVideo.objects.select_related("product").all()

        product_id = self.request.query_params.get("product")
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        return queryset.order_by("order")