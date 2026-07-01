# bakery_backend/routing.py
from django.urls import path
from support.routing import websocket_urlpatterns as support_ws

# ما روتینگ را از اپلیکیشن support می‌گیریم و اینجا ترکیب می‌کنیم
websocket_urlpatterns = []
websocket_urlpatterns += support_ws