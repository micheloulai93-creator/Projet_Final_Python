from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'client', 'agent', 'sujet', 'statut', 'created_at', 'updated_at'
    ]
    list_filter = ['statut', 'created_at']
    search_fields = ['client__username', 'client__email', 'agent__username', 'sujet']
    list_editable = ['statut', 'agent']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'conversation', 'expediteur', 'contenu_court', 
        'est_lu', 'created_at'
    ]
    list_filter = ['est_lu', 'created_at']
    search_fields = ['expediteur__username', 'contenu']
    readonly_fields = ['created_at']
    
    def contenu_court(self, obj):
        return obj.contenu[:50] + '...' if len(obj.contenu) > 50 else obj.contenu
    contenu_court.short_description = 'Message'