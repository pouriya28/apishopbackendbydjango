from django.contrib import admin
from .models.address import Address
from .models.user import User

# نمایش آدرس‌ها به صورت خطی در صفحه کاربر
class AddressInline(admin.TabularInline):
    model = Address
    extra = 1
    fields = ('tag_name', 'city', 'phone_number', 'is_default')
    show_change_link = True

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    # ستون‌های نمایشی در لیست کاربران
    list_display = ('get_identifier', 'username', 'is_active', 'is_staff', 'created_at')
    
    # فیلترهای سمت راست
    list_filter = ('is_active', 'is_staff', 'created_at')
    
    # فیلدهای قابل جستجو
    search_fields = ('email', 'phone', 'username')
    
    # ترتیب نمایش فیلدها در صفحه ویرایش
    fieldsets = (
        ('اطلاعات هویتی', {'fields': ('username', 'email', 'phone', 'password')}),
        ('دسترسی‌ها', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('تاریخ‌ها', {'fields': ('last_login', 'created_at')}),
    )
    readonly_fields = ('created_at', 'last_login')
    
    # اضافه کردن آدرس‌ها به صفحه کاربر
    inlines = [AddressInline]

    def get_identifier(self, obj):
        return obj.email or obj.phone or "بدون شناسه"
    get_identifier.short_description = 'ایمیل / شماره تلفن'


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'tag_name', 'city', 'province', 'is_default')
    list_filter = ('province', 'is_default', 'created_at')
    search_fields = ('user__email', 'user__phone', 'full_name', 'address', 'postal_code')
    
    # مرتب‌سازی بر اساس کاربر و سپس تازه‌ترین آدرس
    ordering = ('user', '-created_at')
    
    # استفاده از autocomplete برای انتخاب راحت‌تر کاربر در آدرس‌های زیاد
    autocomplete_fields = ['user']