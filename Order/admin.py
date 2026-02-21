from django.contrib import admin
from django.utils.html import format_html
from .models.order import Order
from .models.order_item import OrderItem
from .models.status_history import OrderStatusHistory

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_id_snapshot', 'price', 'discount_percentage', 'get_item_total')
    fields = ('product', 'product_name', 'quantity', 'price', 'discount_percentage', 'get_item_total')
    
    def get_item_total(self, obj):
        if obj.price:
            total = (obj.price * obj.quantity)
            return f"{total:,} تومان"
        return "-"
    get_item_total.short_description = "قیمت نهایی آیتم"

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('old_status', 'new_status', 'changed_by', 'created_at', 'note')
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number', 'user', 'colored_status', 
        'get_final_amount', 'created_at', 'payment_tracking_code'
    )
    list_filter = ('status', 'created_at', 'province')
    search_fields = ('order_number', 'full_name', 'phone_number', 'payment_tracking_code')
    readonly_fields = (
        'order_number', 'total_price_display', 'final_amount_display', 
        'ip_address', 'paid_at', 'shipped_at', 'delivered_at', 'canceled_at'
    )
    
    fieldsets = (
        ('اطلاعات اصلی', {
            'fields': (('order_number', 'status'), ('user', 'ip_address'))
        }),
        ('اطلاعات گیرنده', {
            'fields': (('full_name', 'phone_number', 'email'), ('province', 'city'), 'address', 'postal_code')
        }),
        ('مبالغ و پرداخت', {
            'fields': (('shipping_cost', 'discount_amount'), ('total_price_display', 'final_amount_display'), ('payment_method', 'payment_tracking_code', 'paid_at'))
        }),
    )
    
    inlines = [OrderItemInline, OrderStatusHistoryInline]

    # نمایش رنگی وضعیت‌ها در لیست
    def colored_status(self, obj):
        colors = {
            Order.Status.PENDING: '#FFA500',   # نارنجی
            Order.Status.PAID: '#28A745',      # سبز
            Order.Status.DELIVERED: '#007BFF', # آبی
            Order.Status.CANCELED: '#DC3545',  # قرمز
            Order.Status.PROCESSING: '#17A2B8',# فیروزه‌ای
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<b style="color: {};">{}</b>',
            color,
            obj.get_status_display()
        )
    colored_status.short_description = "وضعیت"

    def get_final_amount(self, obj):
        return f"{obj.final_amount:,} تومان"
    get_final_amount.short_description = "مبلغ قابل پرداخت"

    def total_price_display(self, obj):
        return f"{obj.total_price:,} تومان"
    total_price_display.short_description = "جمع کل اقلام"

    def final_amount_display(self, obj):
        return f"{obj.final_amount:,} تومان"
    final_amount_display.short_description = "مبلغ نهایی (با تخفیف و ارسال)"

    # متد برای ثبت تغییر وضعیت با یادداشت از طریق ادمین (در صورت نیاز به لاگ کردن تغییرات ادمین)
    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data:
            # اینجا می‌توان منطق تغییر وضعیت را از طریق متد مدل فراخوانی کرد
            # اما چون متد مدل شما نیاز به پارامترهای خاص دارد، مستقیماً ذخیره می‌کنیم
            # و تاریخچه به صورت خودکار توسط متد change_status (اگر در ویو صدا زده شود) یا دستی اینجا اضافه می‌شود.
            pass
        super().save_model(request, obj, form, change)