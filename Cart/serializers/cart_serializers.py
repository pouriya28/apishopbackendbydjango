from rest_framework import serializers

from Cart.models import Cart

from .cart_item_serializers import CartItemSerializer


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()
    total_items_count = serializers.ReadOnlyField()
    has_price_changes = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = [
            "id",
            "items",
            "total_price",
            "total_items_count",
            "has_price_changes",
            "created_at",
            "updated_at",
        ]

    def get_has_price_changes(self, obj):
        return any(
            item.price_at_addition != item.product.final_price
            for item in obj.items.all()
        )
