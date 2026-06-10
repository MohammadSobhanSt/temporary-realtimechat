from django.urls import re_path
from . import consumers


websocket_urlpatterns = [
    re_path(r"ws/chat/(?P<username>[^/]+)/$", consumers.PrivateChatConsumer.as_asgi()),
    re_path(r"ws/chat/group/(?P<group_id>[^/]+)/$", consumers.GroupChatConsumer.as_asgi()),
]
