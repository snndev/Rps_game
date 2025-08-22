import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.core.asgi import get_asgi_application
import Main.routing  # 👈 o‘z app nomingizni yozasiz

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'RPS_game.settings')
django.setup()

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            app_name.routing.websocket_urlpatterns
        )
    ),
})
