# support/urls.py
from django.urls import path
from .views import ChatFileUploadView, create_conversation, list_conversations

urlpatterns = [
    # مسیر برای مشتری (ساخت چت)
    path('conversation/', create_conversation, name='create-conversation'),
    
    # مسیر برای استاف (لیست کردن همه چت‌ها) - دقت کنید که اسلش آخر حتما باشد
    path('conversations/', list_conversations, name='list-conversations'),
    
    # مسیر آپلود فایل
    path('upload/<uuid:room_id>/', ChatFileUploadView.as_view(), name='chat-file-upload'),
]