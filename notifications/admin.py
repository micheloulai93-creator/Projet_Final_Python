from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'destinataire', 'titre', 'type_notification', 
        'est_lu', 'created_at'
    ]
    list_filter = ['type_notification', 'est_lu', 'created_at']
    search_fields = ['destinataire__username', 'destinataire__email', 'titre', 'message']
    list_editable = ['est_lu']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Destinataire', {
            'fields': ('destinataire',)
        }),
        ('Contenu', {
            'fields': ('type_notification', 'titre', 'message', 'lien')
        }),
        ('Statut', {
            'fields': ('est_lu', 'created_at')
        }),
    )