from django.contrib import admin
from .models import Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    # ستون‌های نمایشی در جدول اصلی
    list_display = (
        'display_name_in_admin', 
        'product', 
        'rating_stars', 
        'is_approved', 
        'created_at',
        'is_reply'
    )
    
    # فیلترهای کاربردی
    list_filter = ('is_approved', 'rating', 'created_at', 'product')
    
    # جستجو در نام کاربر، ایمیل، متن نظر و محصول
    search_fields = (
        'user__email', 'user__phone', 'guest_name', 
        'guest_email', 'text', 'product__name'
    )
    
    # فیلدهای فقط خواندنی برای امنیت دیتای ثبت شده
    readonly_fields = ('ip_address', 'created_at', 'updated_at')
    
    # اکشن‌های سریع برای تایید یا عدم تایید دسته‌جمعی
    actions = ['approve_comments', 'disapprove_comments']

    # سازمان‌دهی فیلدها در صفحه ویرایش
    fieldsets = (
        ('اطلاعات نویسنده', {
            'fields': (('user', 'parent'), ('guest_name', 'guest_email'), 'ip_address')
        }),
        ('محتوای نظر', {
            'fields': ('product', 'rating', 'text', 'is_approved')
        }),
        ('زمان‌بندی', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',) # این بخش را به صورت پیش‌فرض مخفی می‌کند
        }),
    )

    # نمایش ستاره به جای عدد در لیست (بصری‌تر)
    def rating_stars(self, obj):
        return "⭐" * obj.rating
    rating_stars.short_description = "امتیاز"

    # نمایش نام نویسنده در لیست ادمین
    def display_name_in_admin(self, obj):
        return obj.display_name
    display_name_in_admin.short_description = "نویسنده"

    # تشخیص اینکه آیا این نظر یک پاسخ (Reply) است یا خیر
    def is_reply(self, obj):
        return bool(obj.parent)
    is_reply.boolean = True
    is_reply.short_description = "پاسخ؟"

    # متدهای مربوط به Actions (عملیات گروهی)
    @admin.action(description="تایید نظرات انتخاب شده")
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="عدم تایید نظرات انتخاب شده")
    def disapprove_comments(self, request, queryset):
        queryset.update(is_approved=False)