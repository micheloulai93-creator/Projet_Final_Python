import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'
        
        if not self.scope['user'].is_authenticated:
            await self.close()
            return
        
        self.user = self.scope['user']
        
        if not await self.conversation_exists(self.conversation_id):
            await self.close()
            return
        
        if not await self.user_has_access(self.user, self.conversation_id):
            await self.close()
            return
        
        # ========== ASSIGNATION AUTOMATIQUE DE L'AGENT ==========
        if self.user.role == 'client':
            agent_id = await self.get_conversation_agent_id(self.conversation_id)
            
            if not agent_id:
                agent_en_ligne = await self.get_online_agent()
                if agent_en_ligne:
                    await self.update_conversation_agent(self.conversation_id, agent_en_ligne.id)
                    print(f"✅ Conversation {self.conversation_id} assignée à l'agent {agent_en_ligne.username}")
                    
                    # Notifier l'agent
                    await self.channel_layer.group_send(
                        f'user_{agent_en_ligne.id}',
                        {
                            'type': 'agent_notification',
                            'conversation_id': self.conversation_id,
                            'client_name': await self.get_client_name(self.conversation_id),
                            'message_preview': "Nouvelle conversation"
                        }
                    )
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        
        # Notifier la présence
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'presence_update',
                'user': self.user.username,
                'user_id': self.user.id,
                'user_role': self.user.role,
                'is_online': True
            }
        )
    
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name') and hasattr(self, 'user'):
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'presence_update',
                    'user': self.user.username,
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'is_online': False
                }
            )
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type', 'message')
        
        if msg_type == 'message':
            message = data['message']
            message_id = data.get('message_id', str(hash(message)))
            
            await self.save_message(self.user, self.conversation_id, message)
            
            # Diffuser le message
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'message_id': message_id,
                    'user': self.user.username,
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'sender_channel': self.channel_name
                }
            )
            
            # ========== NOTIFICATIONS DIFFÉRENCIÉES ==========
            if self.user.role == 'client':
                agent_id = await self.get_conversation_agent_id(self.conversation_id)
                if agent_id:
                    await self.channel_layer.group_send(
                        f'user_{agent_id}',
                        {
                            'type': 'agent_notification',
                            'conversation_id': self.conversation_id,
                            'client_name': await self.get_client_name(self.conversation_id),
                            'message_preview': message[:50]
                        }
                    )
            else:
                client_id = await self.get_conversation_client_id(self.conversation_id)
                if client_id:
                    await self.channel_layer.group_send(
                        f'user_{client_id}',
                        {
                            'type': 'client_notification',
                            'conversation_id': self.conversation_id,
                            'agent_name': self.user.get_full_name() or self.user.username,
                            'message_preview': message[:50]
                        }
                    )
        
        elif msg_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'user': self.user.username,
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'is_typing': data.get('is_typing', False),
                    'sender_channel': self.channel_name
                }
            )
    
    async def chat_message(self, event):
        if event.get('sender_channel') == self.channel_name:
            return
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'message_id': event.get('message_id'),
            'user': event['user'],
            'user_id': event['user_id'],
            'user_role': event['user_role']
        }))
    
    async def typing_indicator(self, event):
        if event.get('sender_channel') == self.channel_name:
            return
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'user': event['user'],
            'user_id': event['user_id'],
            'user_role': event['user_role'],
            'is_typing': event['is_typing']
        }))
    
    async def presence_update(self, event):
        await self.send(text_data=json.dumps({
            'type': 'presence',
            'user': event['user'],
            'user_id': event['user_id'],
            'user_role': event['user_role'],
            'is_online': event['is_online']
        }))
    
    # ========== MÉTHODES SYNC_TO_ASYNC ==========
    
    @database_sync_to_async
    def conversation_exists(self, conversation_id):
        return Conversation.objects.filter(id=conversation_id).exists()
    
    @database_sync_to_async
    def user_has_access(self, user, conversation_id):
        try:
            conv = Conversation.objects.get(id=conversation_id)
            if user.role in ['admin', 'agent']:
                return True
            return conv.client == user
        except Conversation.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, user, conversation_id, message):
        conversation = Conversation.objects.get(id=conversation_id)
        return Message.objects.create(
            conversation=conversation,
            expediteur=user,
            contenu=message
        )
    
    @database_sync_to_async
    def get_conversation(self, conversation_id):
        try:
            return Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return None
    
    @database_sync_to_async
    def get_conversation_agent_id(self, conversation_id):
        try:
            conv = Conversation.objects.get(id=conversation_id)
            return conv.agent_id
        except Conversation.DoesNotExist:
            return None
    
    @database_sync_to_async
    def get_conversation_client_id(self, conversation_id):
        try:
            conv = Conversation.objects.get(id=conversation_id)
            return conv.client_id
        except Conversation.DoesNotExist:
            return None
    
    @database_sync_to_async
    def get_client_name(self, conversation_id):
        try:
            conv = Conversation.objects.get(id=conversation_id)
            return conv.client.get_full_name() or conv.client.username
        except Conversation.DoesNotExist:
            return "Client"
    
    @database_sync_to_async
    def get_online_agent(self):
        return User.objects.filter(role='agent', is_online=True).first()
    
    @database_sync_to_async
    def update_conversation_agent(self, conversation_id, agent_id):
        Conversation.objects.filter(id=conversation_id).update(agent_id=agent_id)
        
        
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from .models import Conversation, Message

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope['url_route']['kwargs']['conversation_id']
        self.room_group_name = f'chat_{self.conversation_id}'
        
        if not self.scope['user'].is_authenticated:
            await self.close()
            return
        
        self.user = self.scope['user']
        
        if not await self.conversation_exists(self.conversation_id):
            await self.close()
            return
        
        if not await self.user_has_access(self.user, self.conversation_id):
            await self.close()
            return
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        
        # Marquer comme lus les messages reçus
        await self.mark_messages_as_read(self.conversation_id, self.user)
    
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
    
    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get('type', 'message')
        
        if msg_type == 'message':
            message = data['message']
            
            # Sauvegarder le message
            msg = await self.save_message(self.user, self.conversation_id, message)
            
            # Diffuser le message
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'chat_message',
                    'message': message,
                    'message_id': msg.id,
                    'user': self.user.username,
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'sender_channel': self.channel_name
                }
            )
        
        elif msg_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_indicator',
                    'user': self.user.username,
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'is_typing': data.get('is_typing', False),
                    'sender_channel': self.channel_name
                }
            )
        
        elif msg_type == 'mark_read':
            # Marquer les messages comme lus
            await self.mark_messages_as_read(self.conversation_id, self.user)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'messages_read',
                    'user_id': self.user.id,
                    'user_role': self.user.role,
                    'sender_channel': self.channel_name
                }
            )
    
    async def chat_message(self, event):
        if event.get('sender_channel') == self.channel_name:
            return
        await self.send(text_data=json.dumps({
            'type': 'message',
            'message': event['message'],
            'message_id': event['message_id'],
            'user': event['user'],
            'user_id': event['user_id'],
            'user_role': event['user_role']
        }))
        
        # Marquer comme lu automatiquement
        await self.mark_messages_as_read(self.conversation_id, self.user)
    
    async def typing_indicator(self, event):
        if event.get('sender_channel') == self.channel_name:
            return
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'user': event['user'],
            'user_id': event['user_id'],
            'user_role': event['user_role'],
            'is_typing': event['is_typing']
        }))
    
    async def messages_read(self, event):
        if event.get('sender_channel') == self.channel_name:
            return
        await self.send(text_data=json.dumps({
            'type': 'read_receipt',
            'user_id': event['user_id'],
            'user_role': event['user_role']
        }))
    
    @database_sync_to_async
    def conversation_exists(self, conversation_id):
        return Conversation.objects.filter(id=conversation_id).exists()
    
    @database_sync_to_async
    def user_has_access(self, user, conversation_id):
        try:
            conv = Conversation.objects.get(id=conversation_id)
            if user.role in ['admin', 'agent']:
                return True
            return conv.client == user
        except Conversation.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, user, conversation_id, message):
        conversation = Conversation.objects.get(id=conversation_id)
        return Message.objects.create(
            conversation=conversation,
            expediteur=user,
            contenu=message
        )
    
    @database_sync_to_async
    def mark_messages_as_read(self, conversation_id, user):
        """Marque tous les messages de la conversation comme lus"""
        conversation = Conversation.objects.get(id=conversation_id)
        return Message.objects.filter(
            conversation=conversation
        ).exclude(expediteur=user).update(est_lu=True)