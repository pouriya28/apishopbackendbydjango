from rest_framework import serializers
from Order.models.order import Order
from Order.models.status_history import OrderStatusHistory # مدل تاریخچه را ایمپورت کن

# ۱. این سریالایزر برای نمایشِ لیستِ تغییراتِ قبلی است (خروجی)
class OrderStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.ReadOnlyField(source='changed_by.get_full_name')
    # نمایش متن فارسی وضعیت‌ها
    old_status_display = serializers.CharField(source='get_old_status_display', read_only=True)
    new_status_display = serializers.CharField(source='get_new_status_display', read_only=True)

    class Meta:
        model = OrderStatusHistory
        fields = [
            'id', 'old_status', 'old_status_display', 
            'new_status', 'new_status_display', 
            'changed_by_name', 'note', 'created_at'
        ]

# ۲. این سریالایزر برای انجامِ عملیاتِ تغییرِ وضعیت است (ورودی - کد خودت)
class OrderStatusChangeSerializer(serializers.Serializer):
    """تغییر وضعیت سفارش با کنترل امنیت لاجیک و ثبت تاریخچه"""
    new_status = serializers.ChoiceField(choices=Order.Status.choices)
    note = serializers.CharField(required=False, allow_blank=True, max_length=500)

    def validate_new_status(self, value):
        order = self.context.get("order")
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