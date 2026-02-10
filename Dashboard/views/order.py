# Dashboard/views/order.py
from rest_framework import permissions, viewsets

from Dashboard.serializers.order import UserOrderDashboardSerializer
from Order.models.order import Order


class UserOrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ویوست سفارش‌های داشبورد کاربر
    فقط امکان مشاهده سفارش‌های خود کاربر وجود دارد.
    تغییر وضعیت یا دسترسی به سفارش‌های دیگران غیرمجاز است.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserOrderDashboardSerializer

    def get_queryset(self):
        """
        فقط سفارش‌های کاربر لاگین شده را برمی‌گرداند.
        """
        return Order.objects.filter(user=self.request.user).order_by("-created_at")
