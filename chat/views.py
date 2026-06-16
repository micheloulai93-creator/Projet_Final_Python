from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer


class ConversationListCreateView(generics.ListCreateAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Conversation.objects.all().order_by('-updated_at')
        return Conversation.objects.filter(client=user).order_by('-updated_at')

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


class ConversationDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Conversation.objects.all()
        return Conversation.objects.filter(client=user)


class MessageListView(generics.ListAPIView):
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        conv_id = self.kwargs['conversation_id']
        user = self.request.user
        
        conversation = get_object_or_404(Conversation, id=conv_id)
        
        if user.role in ['agent', 'admin'] or conversation.client == user:
            return Message.objects.filter(conversation_id=conv_id).order_by('created_at')
        
        return Message.objects.none()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_conversation_read(request, pk):
    """Marquer tous les messages d'une conversation comme lus"""
    conversation = get_object_or_404(Conversation, id=pk)
    user = request.user
    
    if user.role in ['agent', 'admin'] or conversation.client == user:
        Message.objects.filter(
            conversation=conversation
        ).exclude(expediteur=user).update(est_lu=True)
    
    return Response({'status': 'ok', 'message': 'Messages marqués comme lus'})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def unread_conversations_count(request):
    """Récupère le nombre de messages non lus par conversation"""
    user = request.user
    
    if user.role in ['agent', 'admin']:
        conversations = Conversation.objects.filter(statut='active')
        total_unread = 0
        result = []
        for conv in conversations:
            unread = Message.objects.filter(
                conversation=conv, 
                est_lu=False
            ).exclude(expediteur=user).count()
            total_unread += unread
            result.append({'id': conv.id, 'unread_count': unread})
        return Response({
            'total_unread': total_unread, 
            'conversations': result
        })
    
    # Pour les clients, seulement leurs conversations
    conversations = Conversation.objects.filter(client=user, statut='active')
    total_unread = 0
    result = []
    for conv in conversations:
        unread = Message.objects.filter(
            conversation=conv, 
            est_lu=False
        ).exclude(expediteur=user).count()
        total_unread += unread
        result.append({'id': conv.id, 'unread_count': unread})
    
    return Response({
        'total_unread': total_unread, 
        'conversations': result
    })