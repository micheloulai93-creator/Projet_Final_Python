from django.urls import path
from .views import (
    ConversationListCreateView, 
    ConversationDetailView, 
    MessageListView,
    mark_conversation_read
)

app_name = 'chat'

urlpatterns = [
    path('conversations/', ConversationListCreateView.as_view(), name='conversation-list'),
    path('conversations/<int:pk>/', ConversationDetailView.as_view(), name='conversation-detail'),
    path('conversations/<int:conversation_id>/messages/', MessageListView.as_view(), name='message-list'),
    path('conversations/<int:pk>/mark-read/', mark_conversation_read, name='mark-read'),
]