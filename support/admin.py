from django.contrib import admin
from .models import Conversation, Message

# نمایش پیام‌ها به صورت خطی در داخل صفحه گفتگو
class MessageInline(admin.TabularInline):
    model = Message
    extra = 0  # فیلد خالی اضافه نمایش ندهد
    readonly_fields = ('sender', 'is_staff_reply', 'created_at')
    can_delete = False # برای امنیت، پیام‌ها در این بخش حذف نشوند
    fields = ('sender', 'is_staff_reply', 'text', 'created_at')

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    # ستون‌های نمایشی در لیست گفتگوها
    list_display = ('room_id_short', 'get_user_display', 'is_active', 'created_at')
    
    # فیلترها برای پیدا کردن گفتگوهای خاص
    list_filter = ('is_active', 'created_at')
    
    # فیلد جستجو بر اساس شناسه، نام مهمان یا یوزرنیم/ایمیل کاربر
    search_fields = ('room_id', 'guest_name', 'user__email', 'user__phone')
    
    # فیلدهایی که نباید تغییر کنند
    readonly_fields = ('room_id', 'created_at')
    
    # اضافه کردن اینلاین پیام‌ها
    inlines = [MessageInline]

    # متد نمایشی برای کوتاه کردن UUID در لیست
    @admin.display(description="شناسه کوتاه")
    def room_id_short(self, obj):
        return str(obj.room_id)[:8]

    # نمایش نام کاربر یا مهمان به صورت تمیز
    @admin.display(description="مشتری")
    def get_user_display(self, obj):
        return obj.user if obj.user else f"مهمان: {obj.guest_name}"

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('get_room_id', 'sender', 'is_staff_reply', 'text_short', 'created_at')
    list_filter = ('is_staff_reply', 'created_at')
    search_fields = ('text', 'conversation__room_id')
    readonly_fields = ('created_at',)

    @admin.display(description="شناسه اتاق")
    def get_room_id(self, obj):
        return str(obj.conversation.room_id)[:8]

    @admin.display(description="متن پیام")
    def text_short(self, obj):
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text