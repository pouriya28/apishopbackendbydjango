#consumers/chat.py
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async

# وارد کردن مدل‌ها و سریالایزر طبق ساختار پروژه شما
from ..models import Conversation, Message
from ..serializers.message import MessageSerializer

class SupportChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'
        self.user = self.scope["user"]

        self.conversation = await self.get_conversation()
        
        # امنیت: بررسی وجود اتاق و سطح دسترسی
        if not self.conversation or not self.conversation.is_active:
            await self.close()
            return
        #?اینجاااااااااااااااااااااااااااااااااااااااااااااااااا
        if self.conversation.user:
            
            if not self.user.is_authenticated or (self.user != self.conversation.user and not self.user.is_staff):
                
                await self.close()
                return
        
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        await self.send_history()

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        """
        دریافت پیام متنی ساده از طریق وب‌ساکت
        نکته: فایل‌ها از طریق API View آپلود می‌شوند و فقط نتیجه‌شان به اینجا می‌آید.
        """
        try:
            data = json.loads(text_data)
            message_text = data.get('message', '').strip()

            if not message_text or len(message_text) > 2000:
                return

            saved_message = await self.save_message(message_text)
            
            # 🔥 نکته مهم: پاس دادن Context برای ساخت URL کامل فایل‌ها
            serializer = MessageSerializer(saved_message)

            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message_data': serializer.data
                }
            )
        except (json.JSONDecodeError, Exception):
            pass

    async def chat_message(self, event):
        """
        این متد هم پیام‌های متنی و هم پیام‌های حاوی فایل (که از View ارسال شده) را پخش می‌کند
        """
        await self.send(text_data=json.dumps({
            'type': 'new_message',
            'data': event['message_data']
        }))

    async def send_history(self):
        messages = await self.get_message_history()
        # در اینجا هم تاریخچه شامل متن و هم فایل‌ها خواهد بود
        serializer = MessageSerializer(messages, many=True)
        
        await self.send(text_data=json.dumps({
            'type': 'chat_history',
            'data': serializer.data
        }))

    # --- متدهای دیتابیس ---

    @sync_to_async
    def get_conversation(self):
        return Conversation.objects.filter(room_id=self.room_id).first()

    @sync_to_async
    def get_message_history(self):
        # دریافت ۵۰ پیام آخر (متن یا فایل)
        return list(self.conversation.messages.all().order_by('created_at')[:50])

    @sync_to_async
    def save_message(self, text):
        is_staff = self.user.is_authenticated and self.user.is_staff
        sender = self.user if self.user.is_authenticated else None
        
        return Message.objects.create(
            conversation=self.conversation,
            sender=sender,
            text=text,
            message_type='text', # پیام‌های مستقیم وب‌ساکت همیشه متنی هستند
            is_staff_reply=is_staff
        )