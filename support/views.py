from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny
from .models import Conversation, Message
from .serializers.message import MessageSerializer
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
# staff_hub/permissions.py
from rest_framework.permissions import BasePermission
from staff_hub.permissions import IsStaffUser
import os
@api_view(['GET'])
@permission_classes([IsStaffUser]) # جایگزین IsAdminUser شد
def list_conversations(request):
    conversations = Conversation.objects.all().order_by('-created_at')
    
    data = []
    for c in conversations:
        last_msg = Message.objects.filter(conversation=c).last()
        data.append({
            'room_id': str(c.room_id),
            'name': c.user.username if c.user else c.guest_name,
            'last_message': last_msg.text if last_msg else "بدون پیام",
            'last_message_time': last_msg.created_at if last_msg else c.created_at,
            'is_active': c.is_active
        })
    return Response(data)
@api_view(['POST'])
@permission_classes([AllowAny])
def create_conversation(request):
    # ایجاد یک گفتگوی جدید (برای مهمان یا کاربر لاگین شده)
    user = request.user if request.user.is_authenticated else None
    guest_name = request.data.get('guest_name', 'مهمان')
    
    conversation = Conversation.objects.create(
        user=user,
        guest_name=guest_name if not user else None
    )
    
    return Response({
        'room_id': str(conversation.room_id),
        'status': 'created'
    }, status=status.HTTP_201_CREATED)

class ChatFileUploadView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [AllowAny] # در صورت نیاز به احراز هویت تغییر دهید

    def post(self, request, room_id):
        try:
            conversation = Conversation.objects.get(room_id=room_id, is_active=True)
        except Conversation.DoesNotExist:
            return Response({"error": "گفتگو یافت نشد یا بسته شده است."}, status=404)

        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "فایلی ارسال نشده است."}, status=400)
        ext = os.path.splitext(file_obj.name)[1].lower()
        msg_type = 'image' if ext in ['.jpg', '.jpeg', '.png', '.gif'] else 'file'
        if ext in ['.mp4', '.m4v']: msg_type = 'video'

        data = request.data.copy()
        if not data.get('text'):
            data['text'] = ""
        # ساخت پیام حاوی فایل


        serializer = MessageSerializer(data=data, context={'request': request})
        if serializer.is_valid():
            message=serializer.save(
                conversation=conversation,
                file=file_obj,
                message_type=msg_type,
                sender=request.user if request.user.is_authenticated else None,
                is_staff_reply=request.user.is_authenticated and request.user.is_staff
            )

            # --- بخش مهم: اطلاع‌رسانی به وب‌ساکت ---
            # اینجا باید به بقیه افراد توی اون اتاق خبر بدیم که فایل جدید اومده
            from channels.layers import get_channel_layer
            from asgiref.sync import async_to_sync
            
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"chat_{room_id}",
                {
                    "type": "chat_message",
                    "message_data": MessageSerializer(message).data
                }
            )

            return Response(MessageSerializer(message).data, status=201)
        
        print(serializer.errors)  # برای دیباگ
        return Response(serializer.errors, status=400)