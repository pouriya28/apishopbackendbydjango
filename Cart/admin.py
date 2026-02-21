from django.contrib import admin
from .models import Cart, CartItem

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0  # تعداد سطر خالی اضافی برای افزودن
    raw_id_fields = ('product',)  # برای محصولات زیاد، به جای دراپ‌داون، پنجره جستجو باز می‌کند
    readonly_fields = ('price_at_addition', 'get_total_item_price')
    fields = ('product', 'quantity', 'price_at_addition', 'get_total_item_price')

    def get_total_item_price(self, obj):
        if obj.id:
            return f"{obj.total_price:,} تومان"
        return "-"
    get_total_item_price.short_description = "قیمت کل این آیتم"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = (
        'id', 
        'get_owner', 
        'is_active', 
        'get_items_count', 
        'get_total_cart_price', 
        'created_at'
    )
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ('id', 'user__email', 'user__phone', 'session_key')
    readonly_fields = ('id', 'created_at', 'updated_at', 'get_total_cart_price')
    
    inlines = [CartItemInline]

    # متد نمایش مالک (کاربر یا مهمان)
    def get_owner(self, obj):
        if obj.user:
            return f"👤 {obj.user}"
        return f"🌐 مهمان ({obj.session_key[:8]}...)"
    get_owner.short_description = "مالک سبد"

    # نمایش تعداد کل آیتم‌ها در لیست
    def get_items_count(self, obj):
        return obj.total_items_count
    get_items_count.short_description = "تعداد کالاها"

    # نمایش قیمت کل سبد در لیست
    def get_total_cart_price(self, obj):
        return f"{obj.total_price:,} تومان"
    get_total_cart_price.short_description = "مبلغ کل سبد"


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'cart', 'quantity', 'price_at_addition', 'get_item_total')
    list_filter = ('cart__is_active',)
    search_fields = ('product__name', 'cart__id')
    raw_id_fields = ('cart', 'product')

    def get_item_total(self, obj):
        return f"{obj.total_price:,} تومان"
    get_item_total.short_description = "قیمت نهایی"