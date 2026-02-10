# admin.py
from django.contrib import admin
from .models import Category, Product, ProductImage, ProductVideo

# --- ۱. تعریف Inline Admin برای گالری ---

class ProductImageInline(admin.TabularInline):
    """
    نمایش تصاویر گالری محصول در قالب جدول (Tabular) در صفحه Product.
    """
    model = ProductImage
    extra = 1  # تعداد فرم‌های خالی که در انتها نمایش داده می‌شود
    fields = ('image', 'caption', 'is_main', 'order')
    # اگر می‌خواهید هنگام ذخیره، تصویر شاخص به صورت خودکار set شود،
    # بهتر است is_main فقط برای یک تصویر فعال باشد. این منطق باید با سیگنال/متد save مدیریت شود.


class ProductVideoInline(admin.StackedInline):
    """
    نمایش ویدیوهای محصول در قالب Stacked (بلوک) در صفحه Product.
    """
    model = ProductVideo
    extra = 1
    fields = ('title', 'video_url', 'is_active', 'order')

# --- ۲. ثبت مدل Category (بدون تغییر) ---

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'slug_fa')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    fieldsets = (
        (None, {'fields': ('name', 'slug', 'slug_fa')}),
    )

# --- ۳. ثبت مدل Product (با Inlineها و فیلدهای جدید) ---

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # نمایش فیلدهای discount_percentage و cover_image
    list_display = (
        'name', 'category', 'price', 'final_price', 'discount_percentage',
        'stock', 'available', 'is_special', 'created_at'
    )
    # فیلتر کردن بر اساس فیلدهای جدید
    list_filter = ('available', 'is_special', 'category', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'stock', 'available', 'is_special', 'discount_percentage')
    
    # 🌟 افزودن Inline Adminها در اینجا
    inlines = [
        ProductImageInline,
        ProductVideoInline,
    ]

    fieldsets = (
        ("اطلاعات اصلی", {
            'fields': ('name', 'slug', 'slug_fa', 'category', 'description', 'cover_image')
        }),
        ("قیمت، موجودی و تخفیف", {
            'fields': ('price', 'stock', 'available', 'is_special', 'discount_percentage')
        }),
        ("تاریخ‌ها", {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    # final_price یک Property است، نه فیلد دیتابیس، پس باید readonly باشد.
    readonly_fields = ('created_at', 'updated_at', 'final_price') 
    
    # 🌟 ثبت مدل‌های گالری و ویدیو در ادمین (ضروری نیست ولی برای مدیریت بهتر توصیه می‌شود)
    # توجه: نیازی به register کردن مجدد این مدل‌ها نیست چون توسط Inlineها مدیریت می‌شوند.
    # اگر می‌خواهید به صورت جداگانه در پنل ادمین نمایش داده شوند، آنگاه register کنید.