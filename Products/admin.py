from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductImage, ProductVideo

# مدیریت تصاویر به صورت در خطی در صفحه محصول
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    readonly_fields = ('preview',)
    fields = ('image', 'preview', 'caption', 'is_main', 'order')

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 5px;" />', obj.image.url)
        return "بدون تصویر"
    preview.short_description = "پیش‌نمایش"

# مدیریت ویدیوها به صورت در خطی
class ProductVideoInline(admin.TabularInline):
    model = ProductVideo
    extra = 0
    fields = ('title', 'video_url', 'is_active', 'order')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'slug_fa')
    search_fields = ('name', 'slug', 'slug_fa')
    # اسلاگ‌ها معمولاً خودکار ساخته می‌شوند، پس آن‌ها را فقط خواندنی می‌کنیم یا در پنل نمایش می‌دهیم
    readonly_fields = ('slug', 'slug_fa')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # ستون‌های نمایشی اصلی
    list_display = (
        'get_image', 'name', 'category', 'price_display', 
        'stock', 'available', 'is_special', 'discount_display'
    )
    
    list_filter = ('category', 'available', 'is_special', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('slug', 'slug_fa', 'created_at', 'updated_at', 'final_price_display')
    
    # چیدمان فیلدها در صفحه ویرایش
    fieldsets = (
        ('اطلاعات پایه', {
            'fields': (('name', 'category'), ('slug', 'slug_fa'), 'description')
        }),
        ('موجودی و قیمت', {
            'fields': (('price', 'stock'), ('available', 'is_special', 'discount_percentage'), 'final_price_display')
        }),
        ('تصویر شاخص', {
            'fields': ('cover_image',),
            'description': "تصویر اصلی محصول را از گالری زیر انتخاب کنید."
        }),
        ('زمان‌بندی', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ProductImageInline, ProductVideoInline]

    # نمایش تصویر شاخص در لیست محصولات
    def get_image(self, obj):
        if obj.cover_image and obj.cover_image.image:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 5px;" />', obj.cover_image.image.url)
        return "🖼️"
    get_image.short_description = "تصویر"
# نمایش قیمت با فرمت پول
    def price_display(self, obj):
        if obj.price is not None:
            return f"{obj.price:,} تومان"
        return "0 تومان"
    price_display.short_description = "قیمت پایه"

    # نمایش قیمت نهایی (محاسباتی)
    def final_price_display(self, obj):
        if obj.final_price is not None:
            return f"{obj.final_price:,} تومان"
        return "محاسبه پس از ذخیره"
    final_price_display.short_description = "قیمت با تخفیف"

    # نمایش درصد تخفیف با رنگ متمایز
    def discount_display(self, obj):
        if obj.discount_percentage > 0:
            return format_html('<span style="color: red; font-weight: bold;">%{}</span>', obj.discount_percentage)
        return "-"
    discount_display.short_description = "تخفیف"

# ثبت جداگانه تصاویر برای مدیریت کلی (اختیاری)
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('preview', 'product', 'is_main', 'order')
    list_filter = ('is_main', 'product__category')
    
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="100" />', obj.image.url)
        return "بدون تصویر"