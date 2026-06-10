import json
from channels.generic.websocket import AsyncWebsocketConsumer
import redis
from django.conf import settings


class PrivateChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.sender = self.scope["user"].username
        self.receiver = self.scope["url_route"]["kwargs"]["username"]

        self.redis_client = redis.Redis(
            host=settings.REDIS_CONFIG['host'],
            port=settings.REDIS_CONFIG['port'],
            db=settings.REDIS_CONFIG['db'],
            decode_responses=True
        )

        users = sorted([self.sender, self.receiver])
        self.room_group_name = f"chat_{users[0]}_{users[1]}"

        await self.channel_layer.group_add(self.room_group_name,
                                           self.channel_name)

        await self.accept()
        
        await self.load_recent_messages()


    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name,
                                         self.channel_name)


    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json["message"]
        sender = text_data_json["sender"]
        pk = f"{self.room_group_name}:messages:pk"
        message_pk = self.redis_client.incr(pk)

        message_data = {
            'sender': sender,
            'message': message,
            "pk": message_pk,
        }

        await self.channel_layer.group_send(
                self.room_group_name, {
                    "type": "chat.message",
                    "message": message,
                    "sender": sender,
                    "pk": message_pk})

        room_messages_key = f"{self.room_group_name}:messages"

        self.redis_client.hset(f"{self.room_group_name}:message_{message_pk}",
            mapping={
            "content":message,
            "sender":sender,
            "pk":message_pk})

        self.redis_client.expire(f"{self.room_group_name}:message_{message_pk}", 600)

        self.redis_client.lpush(room_messages_key, json.dumps(message_data))
        self.redis_client.expire(room_messages_key, 600) # we should give this from user with some choices.


    async def chat_message(self, event):
        message = event["message"]
        sender = event["sender"]
        pk = event["pk"]

        await self.send(text_data=json.dumps({
            "message":message,
            "sender":sender,
            "pk":pk}))


    async def load_recent_messages(self):
        room_message_key = f"{self.room_group_name}:messages"
        messages = self.redis_client.lrange(room_message_key, 0, -1)

        for message in reversed(messages):
            message_dict = json.loads(message)
            print(message_dict["pk"])
            await self.send(text_data=message)


class GroupChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_id = self.scope["url_route"]["kwargs"]["group_id"]
        self.room_group_name = f"chat_{self.group_id}"

        await self.channel_layer.group_add(self.room_group_name,
                                           self.channel_name)

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name,
                                               self.channel_name)

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json["message"]
        sender = text_data_json["sender"]

        await self.channel_layer.group_send(
            self.room_group_name, {
                "type": "group.message", 
                "message": message,
                "sender":sender
                }
        )

    async def group_message(self, event):
        message = event["message"]
        sender = event["sender"]

        await self.send(text_data=json.dumps({
            "message":message,
            "sender":sender}))
