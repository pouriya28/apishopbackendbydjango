from django.urls import re_path
from support.consumers.chat import SupportChatConsumer

websocket_urlpatterns = [
    # استفاده از regex برای دریافت UUID اتاق
    re_path(r'ws/support/(?P<room_id>[^/]+)/$', SupportChatConsumer.as_asgi()),
]