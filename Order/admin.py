from django.contrib import admin
from django.utils.html import format_html

from .models.order import Order
from .models.order_item import OrderItem
from .models.status_history import OrderStatusHistory


class OrderItemInline(admin.TabularInline):
    """نمایش آیتم‌های سفارش در داخل صفحه جزئیات سفارش"""

    model = OrderItem
    extra = 0
    readonly_fields = [
        "product_id_snapshot",
        "product_name",
        "price",
        "quantity",
        "discount_percentage",
        "total_item_price",
    ]
    fields = [
        "product",
        "product_name",
        "price",
        "quantity",
        "discount_percentage",
        "total_item_price",
    ]

    def total_item_price(self, obj):
        # محاسبه قیمت کل هر ردیف در پنل ادمین
        if obj.price and obj.quantity:
            return f"{obj.price * obj.quantity:,} تومان"
        return "-"

    total_item_price.short_description = "قیمت کل ردیف"


class OrderStatusHistoryInline(admin.TabularInline):
    """نمایش تاریخچه تغییرات وضعیت در پایین صفحه سفارش"""

    model = OrderStatusHistory
    extra = 0
    readonly_fields = ["old_status", "new_status", "changed_by", "note", "created_at"]
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # تنظیمات نمایش در لیست اصلی
    list_display = [
        "order_number",
        "full_name",
        "colored_status",
        "final_amount_display",
        "created_at",
    ]
    list_filter = ["status", "created_at", "province"]
    search_fields = ["order_number", "full_name", "phone_number"]
    readonly_fields = [
        "order_number",
        "ip_address",
        "paid_at",
        "shipped_at",
        "delivered_at",
        "canceled_at",
    ]

    # اضافه کردن اینلاین‌ها
    inlines = [OrderItemInline, OrderStatusHistoryInline]

    # گروه‌بندی فیلدها در صفحه ویرایش
    fieldsets = (
        ("اطلاعات عمومی", {"fields": ("order_number", "status", "user")}),
        (
            "اطلاعات مشتری و ارسال",
            {
                "fields": (
                    "full_name",
                    "phone_number",
                    "email",
                    "province",
                    "city",
                    "address",
                    "postal_code",
                )
            },
        ),
        (
            "جزئیات مالی",
            {
                "fields": (
                    "discount_amount",
                    "shipping_cost",
                    "payment_method",
                    "payment_tracking_code",
                )
            },
        ),
        (
            "زمان‌بندی و امنیت",
            {
                "fields": (
                    "ip_address",
                    "paid_at",
                    "shipped_at",
                    "delivered_at",
                    "canceled_at",
                ),
                "classes": ("collapse",),  # این بخش را به صورت کشویی مخفی می‌کند
            },
        ),
    )

    def colored_status(self, obj):
        """رنگی کردن وضعیت‌ها برای تشخیص سریع توسط ادمین"""
        colors = {
            "pending": "#FFA500",  # نارنجی
            "paid": "#28a745",  # سبز
            "processing": "#17a2b8",  # آبی ملایم
            "shipped": "#007bff",  # آبی
            "delivered": "#6c757d",  # خاکستری
            "canceled": "#dc3545",  # قرمز
        }
        color = colors.get(obj.status, "black")
        return format_html(
            '<b style="color:{};">{}</b>', color, obj.get_status_display()
        )

    colored_status.short_description = "وضعیت سفارش"

    def final_amount_display(self, obj):
        return f"{obj.final_amount:,} تومان"

    final_amount_display.short_description = "مبلغ قابل پرداخت"


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ["order", "old_status", "new_status", "changed_by", "created_at"]
    list_filter = ["new_status", "created_at"]
    readonly_fields = [
        "order",
        "old_status",
        "new_status",
        "changed_by",
        "note",
        "created_at",
    ]


# Register your models here.
