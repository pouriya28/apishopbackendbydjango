# Order/serializers/order.py
from rest_framework import serializers

from Order.models.order import Order

from .order_item import OrderItemReadSerializer


class OrderReadSerializer(serializers.ModelSerializer):
    """نمایش کامل اطلاعات سفارش به همراه آیتم‌ها و مبالغ محاسباتی"""

    items = OrderItemReadSerializer(many=True, read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    total_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    final_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "status",
            "status_label",
            "items",
            "full_name",
            "phone_number",
            "email",
            "address",
            "postal_code",
            "total_price",
            "discount_amount",
            "shipping_cost",
            "final_amount",
            "payment_method",
            "created_at",
            "shipped_at",
            "delivered_at",
        ]


class OrderCreateSerializer(serializers.ModelSerializer):
    """ایجاد سفارش اولیه توسط کاربر"""

    class Meta:
        model = Order
        fields = [
            "full_name",
            "phone_number",
            "email",
            "province",
            "city",
            "address",
            "postal_code",
        ]

    def create(self, validated_data):
        user = validated_data.pop("user", None)
        request = self.context.get("request")

        # تشخیص IP کاربر حتی در صورت استفاده از پروکسی یا CDN
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")

        return Order.objects.create(user=user, ip_address=ip, **validated_data)
class OrderCheckoutSerializer(serializers.Serializer):
    address_id = serializers.UUIDField()