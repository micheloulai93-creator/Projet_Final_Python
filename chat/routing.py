from django.urls import re_path
from . import consumers
from . import consumers_notifications

websocket_urlpatterns = [
    re_path(r'ws/chat/(?P<conversation_id>\d+)/$', consumers.ChatConsumer.as_asgi()),
    re_path(r'ws/notifications/$', consumers_notifications.NotificationConsumer.as_asgi()),
]