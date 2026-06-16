import json
from channels.generic.websocket import AsyncWebsocketConsumer


class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope['user']
        
        if not self.user.is_authenticated:
            await self.close()
            return
        
        self.room_group_name = f'user_{self.user.id}'
        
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
    
    async def agent_notification(self, event):
        """Notification pour l'agent"""
        await self.send(text_data=json.dumps({
            'type': 'new_message_from_client',
            'conversation_id': event['conversation_id'],
            'client_name': event['client_name'],
            'message_preview': event['message_preview']
        }))
    
    async def client_notification(self, event):
        """Notification pour le client"""
        await self.send(text_data=json.dumps({
            'type': 'new_message_from_agent',
            'conversation_id': event['conversation_id'],
            'agent_name': event['agent_name'],
            'message_preview': event['message_preview']
        }))