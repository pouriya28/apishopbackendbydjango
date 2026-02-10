from rest_framework import serializers

from Order.models.order import Order


class UserOrderDashboardSerializer(serializers.ModelSerializer):
    # نمایش متن فارسی وضعیت (مثلاً "در جریان" به جای "processing")
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    # فرمت‌دهی به مبالغ برای اطمینان از خروجی Decimal
    total_price = serializers.DecimalField(
        max_digits=12,
        decimal_places=0,
        read_only=True,  # 0 برای تومان معمولاً بهتر است
    )
    final_amount = serializers.DecimalField(
        max_digits=12, decimal_places=0, read_only=True
    )

    # فرمت‌دهی به تاریخ‌ها (اختیاری - اگر می‌خواهید در JSON خروجی تمیزتری داشته باشید)
    created_at = serializers.DateTimeField(format="%Y-%m-%d %H:%M", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "status",
            "status_label",
            "total_price",
            "final_amount",
            "created_at",
            "shipped_at",
            "delivered_at",
        ]
        # فقط فیلدهایی که در مدل هستند و در بالا تعریف نشده‌اند را اینجا می‌آوریم
        read_only_fields = [
            "id",
            "order_number",
            "status",
            "shipped_at",
            "delivered_at",
        ]
