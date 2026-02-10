from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from ..models.order import Order
from ..serializers.order import OrderReadSerializer


class CustomerOrderViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderReadSerializer

    def get_queryset(self):
        # اضافه کردن select_related برای بهبود سرعت در لیست سفارشات
        return Order.objects.filter(user=self.request.user).prefetch_related(
            "items__product"
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        try:
            with transaction.atomic():
                order.change_status(
                    new_status=Order.Status.CANCELED,
                    user=request.user,
                    note="لغو شده توسط کاربر",
                )
            return Response({"message": "سفارش با موفقیت لغو شد."})
        except Exception as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
