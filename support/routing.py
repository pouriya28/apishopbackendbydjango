# support/routing.py
from django.urls import re_path
from .consumers.chat import SupportChatConsumer # اینجا از . استفاده می‌کنیم چون داخل همین اپلیکیشن است

websocket_urlpatterns = [
    re_path(
        r'ws/support/(?P<room_id>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/$', 
        SupportChatConsumer.as_asgi()
    ),
]