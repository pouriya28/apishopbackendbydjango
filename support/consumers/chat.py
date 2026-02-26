import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async

# وارد کردن مدل‌ها و سریالایزر طبق ساختار پروژه شما
from ..models import Conversation, Message
from ..serializers.message import MessageSerializer

class SupportChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """
        هنگام تلاش برای اتصال وب‌ساکت
        """
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'

        # بررسی وجود اتاق در دیتابیس
        self.conversation = await self.get_conversation()
        
        if self.conversation and self.conversation.is_active:
            # پیوستن به گروه اختصاصی این گفتگو
            await self.channel_layer.group_add(
                self.room_group_name,
                self.channel_name
            )
            await self.accept()

            # ارسال تاریخچه پیام‌ها به محض اتصال موفق
            await self.send_history()
        else:
            # رد کردن اتصال اگر اتاق معتبر نباشد
            await self.close()

    async def disconnect(self, close_code):
        """
        هنگام قطع اتصال
        """
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        """
        دریافت پیام از سمت کلاینت (فرانت‌اِند)
        """
        data = json.loads(text_data)
        message_text = data.get('message', '').strip()

        if not message_text:
            return

        # ذخیره امن پیام در دیتابیس و تشخیص هویت فرستنده
        saved_message = await self.save_message(message_text)
        
        # تبدیل پیام به فرمت JSON
        serializer = MessageSerializer(saved_message)

        # پخش پیام برای تمام اعضای گروه (پشتیبان و کاربر)
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message_data': serializer.data
            }
        )

    async def chat_message(self, event):
        """
        ارسال پیام دریافتی از گروه به کلاینت
        """
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'data': event['message_data']
        }))

    async def send_history(self):
        """
        ارسال لیست پیام‌های قبلی به کلاینت
        """
        messages = await self.get_message_history()
        serializer = MessageSerializer(messages, many=True)
        
        await self.send(text_data=json.dumps({
            'type': 'chat_history',
            'data': serializer.data
        }))

    # --- متدهای دیتابیس (Async Wrapper) ---

    @sync_to_async
    def get_conversation(self):
        try:
            return Conversation.objects.get(room_id=self.room_id)
        except Conversation.DoesNotExist:
            return None

    @sync_to_async
    def get_message_history(self):
        # دریافت پیام‌ها به ترتیب زمان ارسال
        return list(self.conversation.messages.all().order_by('created_at'))

    @sync_to_async
    def save_message(self, text):
        user = self.scope["user"]
        
        # امنیت: بررسی استاف بودن فقط از طریق سرور (Scope)
        is_staff = user.is_authenticated and user.is_staff
        sender = user if user.is_authenticated else None
        
        return Message.objects.create(
            conversation=self.conversation,
            sender=sender,
            text=text,
            is_staff_reply=is_staff
        )