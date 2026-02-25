# Order/views/admin_views.py
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models.order import Order
from ..serializers.order_status import OrderStatusChangeSerializer


class AdminOrderViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAdminUser]
    queryset = Order.objects.all().prefetch_related("status_history", "items")

    @action(detail=True, methods=["post"], url_path="change-status")
    def change_status(self, request, pk=None):
        order = self.get_object()
        serializer = OrderStatusChangeSerializer(
            data=request.data, context={"order": order, "request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "وضعیت سفارش با موفقیت بروزرسانی شد."})
