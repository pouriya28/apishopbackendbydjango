from django.contrib import admin

from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    # ستون‌هایی که در لیست نمایش داده می‌شوند
    list_display = [
        "display_name",
        "product",
        "rating",
        "is_approved",
        "created_at",
        "is_reply",
    ]

    # فیلترهای سمت راست
    list_filter = ["is_approved", "rating", "created_at"]

    # قابلیت جستجو
    search_fields = ["text", "guest_name", "user__username", "product__title"]

    # اکشن‌های دسته‌جمعی (تایید سریع نظرات)
    actions = ["approve_comments", "disapprove_comments"]

    # فیلدها در صفحه ویرایش
    readonly_fields = ["id", "ip_address", "created_at", "updated_at"]
    fieldsets = (
        (
            "اطلاعات کاربر",
            {"fields": ("user", "guest_name", "guest_email", "ip_address")},
        ),
        (
            "محتوای نظر",
            {"fields": ("product", "parent", "text", "rating", "is_approved")},
        ),
        ("زمان‌بندی", {"fields": ("created_at", "updated_at")}),
    )

    def is_reply(self, obj):
        """نمایش تیک در لیست اگر نظر پاسخ باشد"""
        return obj.parent is not None

    is_reply.boolean = True
    is_reply.short_description = "پاسخ است؟"

    # اکشن تایید دسته‌جمعی
    @admin.action(description="تایید نظرات انتخاب شده")
    def approve_comments(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, "نظرات انتخاب شده با موفقیت تایید شدند.")

    # اکشن لغو تایید دسته‌جمعی
    @admin.action(description="عدم تایید نظرات انتخاب شده")
    def disapprove_comments(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, "تایید نظرات انتخاب شده لغو شد.")
