from rest_framework import filters, viewsets
from django_filters.rest_framework import DjangoFilterBackend
from Order.views.admin_views import AdminOrderViewSet
from Order.models.order import Order 
from staff_hub.permissions import IsStaffUser
from staff_hub.filters import StaffOrderFilter
from staff_hub.serializers.staff_serializers import StaffOrderSerializer
from staff_hub.pagination import StaffPagination
class StaffOrderViewSet(AdminOrderViewSet):
    """
    ویوی اختصاصی برای کارکنان جهت مدیریت و ارسال سفارش‌ها.
    """
    permission_classes = [IsStaffUser] 
    
    queryset = Order.objects.all().select_related(
        "user"
    ).prefetch_related(
        "status_history", 
        "items__product" 
    ).order_by("-created_at")
    pagination_class = StaffPagination
    filter_backends = [
        DjangoFilterBackend, 
        filters.SearchFilter, 
        filters.OrderingFilter
    ]

    pagination_class = StaffPagination

    search_fields = [
        'order_number', 
        'phone_number',
        'full_name',
        'user__phone_number', 
        'user__last_name',
    ]
    
    ordering_fields = ['created_at', 'total_price']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return StaffOrderSerializer 
        return super().get_serializer_class()