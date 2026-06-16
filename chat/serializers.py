from rest_framework import serializers
from .models import Conversation, Message
from accounts.models import User


class UserSimpleSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'role']


class MessageSerializer(serializers.ModelSerializer):
    expediteur_nom = serializers.CharField(source='expediteur.get_full_name', read_only=True)
    expediteur_role = serializers.CharField(source='expediteur.role', read_only=True)
    expediteur_info = UserSimpleSerializer(source='expediteur', read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'conversation', 'expediteur', 'expediteur_nom', 'expediteur_role', 
                  'expediteur_info', 'contenu', 'est_lu', 'created_at']
        read_only_fields = ['id', 'expediteur', 'created_at']


class ConversationSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    client_nom = serializers.CharField(source='client.get_full_name', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)
    client_initials = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    last_message_time = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ['id', 'client', 'agent', 'sujet', 'statut', 'messages',
                  'client_nom', 'agent_nom', 'client_initials', 'last_message',
                  'last_message_time', 'unread_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'client', 'created_at', 'updated_at']

    def get_client_initials(self, obj):
        """Récupère les initiales du client"""
        first = obj.client.first_name[0] if obj.client.first_name else obj.client.username[0]
        last = obj.client.last_name[0] if obj.client.last_name else ''
        return (first + last).upper()

    def get_last_message(self, obj):
        """Récupère le dernier message"""
        last = obj.messages.order_by('-created_at').first()
        return last.contenu[:50] if last else None

    def get_last_message_time(self, obj):
        """Récupère la date du dernier message"""
        last = obj.messages.order_by('-created_at').first()
        return last.created_at if last else obj.updated_at

    def get_unread_count(self, obj):
        """Compte les messages non lus pour l'utilisateur courant"""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.messages.filter(est_lu=False).exclude(expediteur=request.user).count()
        return 0

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)