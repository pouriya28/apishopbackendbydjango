"""
ASGI config for bakery_backend project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import bakery_backend.routing # نام پروژه خودت را جایگزین کن

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bakery_backend.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            bakery_backend.routing.websocket_urlpatterns
        )
    ),
})
