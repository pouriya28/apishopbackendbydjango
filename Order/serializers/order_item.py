# Order/serializers/order_item.py
from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from Order.models.order import Order
from Order.models.order_item import OrderItem
from Products.models import Product


class OrderItemReadSerializer(serializers.ModelSerializer):
    """سریالایزر برای نمایش جزئیات آیتم با استفاده از داده‌های اسنپ‌شات شده"""

    final_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_name",
            "product_slug",
            "price",
            "quantity",
            "discount_percentage",
            "final_price",
            "product_image_url",
            "created_at",
        ]

    def get_final_price(self, obj):
        discount = (obj.price * obj.discount_percentage) / Decimal("100")
        return (obj.price - discount) * obj.quantity


class OrderItemCreateSerializer(serializers.ModelSerializer):
    """سریالایزر برای افزودن محصول به سفارش با کنترل دقیق موجودی"""

    product_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = OrderItem
        fields = ["product_id", "quantity"]

    def validate(self, attrs):
        order = self.context.get("order")
        quantity = attrs.get("quantity")

        if order.status != Order.Status.PENDING:
            raise serializers.ValidationError(
                "امکان افزودن آیتم به سفارشی که در جریان است وجود ندارد."
            )

        try:
            product = Product.objects.get(id=attrs["product_id"])
            if product.stock < quantity:
                raise serializers.ValidationError(
                    f"موجودی محصول '{product.name}' کافی نیست."
                )
            attrs["product_obj"] = product
        except Product.DoesNotExist:
            raise serializers.ValidationError("محصول مورد نظر یافت نشد.")

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        order = self.context["order"]
        product = Product.objects.select_for_update().get(
            id=validated_data["product_id"]
        )
        quantity = validated_data["quantity"]

        if product.stock < quantity:
            raise serializers.ValidationError("موجودی در این لحظه به پایان رسید.")

        product.stock -= quantity
        product.save(update_fields=["stock"])

        return OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
        )
