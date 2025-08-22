import json
from channels.generic.websocket import AsyncWebsocketConsumer

class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_code = self.scope['url_route']['kwargs']['room_code']
        self.room_group_name = f'game_{self.room_code}'

        # Xonaga qo‘shilish
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        # Tanlovni xonadagi boshqa foydalanuvchiga jo‘natish
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'game_move',
                'message': data
            }
        )

    async def game_move(self, event):
        message = event['message']
        await self.send(text_data=json.dumps(message))
