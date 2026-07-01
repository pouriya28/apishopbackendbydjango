import os
import django
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bakery_backend.settings')
django.setup() # بسیار مهم برای جلوگیری از خطاهای AppRegistryNotReady

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import bakery_backend.routing

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            bakery_backend.routing.websocket_urlpatterns
        )
    ),
})