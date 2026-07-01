from django.contrib import admin
from django.utils.html import format_html
from .models import Conversation, Message

class MessageInline(admin.TabularInline):
    """نمایش پیام‌ها به صورت لیست در داخل صفحه گفتگو"""
    model = Message
    extra = 0
    readonly_fields = ('sender', 'is_staff_reply', 'display_file', 'created_at')
    fields = ('sender', 'is_staff_reply', 'text', 'display_file', 'created_at')
    can_delete = False
    
    # متد برای نمایش پیش‌نمایش عکس در اینلاین ادمین
    @admin.display(description="فایل ضمیمه")
    def display_file(self, obj):
        if obj.file:
            if obj.message_type == 'image':
                return format_html('<a href="{0}" target="_blank"><img src="{0}" width="100" style="border-radius:5px;"/></a>', obj.file.url)
            return format_html('<a href="{0}" target="_blank">📁 دریافت فایل</a>', obj.file.url)
        return "---"

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('room_id_short', 'get_user_display', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('room_id', 'guest_name', 'user__email', 'user__phone')
    readonly_fields = ('room_id', 'created_at')
    inlines = [MessageInline]
    list_per_page = 20

    @admin.display(description="شناسه اتاق")
    def room_id_short(self, obj):
        return str(obj.room_id)[:8]

    @admin.display(description="مشتری")
    def get_user_display(self, obj):
        if obj.user:
            return f"👤 {obj.user}"
        return f"👋 مهمان: {obj.guest_name or 'ناشناس'}"

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('get_room_id', 'sender_label', 'is_staff_reply', 'message_preview', 'has_file', 'created_at')
    list_filter = ('is_staff_reply', 'message_type', 'created_at')
    search_fields = ('text', 'conversation__room_id')
    readonly_fields = ('created_at', 'display_full_file')

    @admin.display(description="فرستنده")
    def sender_label(self, obj):
        if obj.is_staff_reply:
            return format_html('<b style="color: #26a69a;">🛠 پشتیبان</b>')
        return obj.sender if obj.sender else "مهمان"

    @admin.display(description="پیش‌نمایش متن")
    def message_preview(self, obj):
        if obj.text:
            return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text
        return format_html('<i style="color: #999;">فایل ارسالی</i>')

    @admin.display(description="فایل", boolean=True)
    def has_file(self, obj):
        return bool(obj.file)

    @admin.display(description="مشاهده فایل")
    def display_full_file(self, obj):
        if obj.file:
            if obj.message_type == 'image':
                return format_html('<img src="{}" width="300" />', obj.file.url)
            return format_html('<a href="{}" target="_blank">مشاهده فایل ضمیمه</a>', obj.file.url)
        return "بدون فایل"

    @admin.display(description="شناسه اتاق")
    def get_room_id(self, obj):
        return str(obj.conversation.room_id)[:8]