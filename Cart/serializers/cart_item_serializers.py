from django.db import transaction
from rest_framework import serializers

from Cart.models import CartItem
from Products.models import Product

from .product_serializers import ProductSummarySerializer


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSummarySerializer(read_only=True)
    total_price = serializers.ReadOnlyField()
    price_changed = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = [
            "id",
            "product",
            "quantity",
            "price_at_addition",
            "total_price",
            "price_changed",
        ]
        read_only_fields = ["id", "price_at_addition"]

    def get_price_changed(self, obj):
        return obj.price_at_addition != obj.product.final_price

    def validate_quantity(self, quantity):
        product = self.instance.product
        if quantity > product.stock:
            raise serializers.ValidationError(
                f"موجودی کافی نیست. موجودی فعلی: {product.stock}"
            )
        return quantity


class AddToCartSerializer(serializers.Serializer):
    product_id = serializers.UUIDField()
    quantity = serializers.IntegerField(min_value=1, max_value=100)

    def validate(self, attrs):
        try:
            product = Product.objects.get(id=attrs["product_id"])
        except Product.DoesNotExist:
            raise serializers.ValidationError({"product_id": "محصول یافت نشد."})

        if attrs["quantity"] > product.stock:
            raise serializers.ValidationError(
                {"quantity": f"موجودی کافی نیست. موجودی فعلی: {product.stock}"}
            )

        attrs["product"] = product
        return attrs

    def save(self, *, cart):
        product = self.validated_data["product"]
        quantity = self.validated_data["quantity"]

        with transaction.atomic():
            product = Product.objects.select_for_update().get(id=product.id)

            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={
                    "price_at_addition": product.final_price,
                    "quantity": quantity,
                },
            )

            if not created:
                new_quantity = cart_item.quantity + quantity
                if new_quantity > product.stock:
                    raise serializers.ValidationError(
                        "مجموع تعداد از موجودی انبار بیشتر است."
                    )

                cart_item.quantity = new_quantity
                cart_item.price_at_addition = product.final_price
                cart_item.save(update_fields=["quantity", "price_at_addition"])

        return cart_item
