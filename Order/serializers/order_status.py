# Order/serializers/order_status.py
from rest_framework import serializers

from Order.models.order import Order


class OrderStatusChangeSerializer(serializers.Serializer):
    """تغییر وضعیت سفارش با کنترل امنیت لاجیک و ثبت تاریخچه"""

    new_status = serializers.ChoiceField(choices=Order.Status.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=500)

    def validate_new_status(self, value):
        order = self.context.get("order")

        # کنترل تغییر وضعیت
        if not order.can_transition_to(value):
            raise serializers.ValidationError(
                f"تغییر وضعیت از '{order.get_status_display()}' به وضعیت انتخابی غیرمجاز است."
            )
        return value

    def save(self, **kwargs):
        order = self.context["order"]
        user = self.context["request"].user

        order.change_status(
            new_status=self.validated_data["new_status"],
            user=user,
            note=self.validated_data.get("note"),
        )
        return order
