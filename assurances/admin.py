from django.contrib import admin
from .models import ProduitAssurance, Souscription


@admin.register(ProduitAssurance)
class ProduitAssuranceAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'nom', 'type_assurance', 'prime_mensuelle', 
        'capital_garanti', 'duree_mois', 'est_actif', 
        'est_populaire', 'est_nouveau', 'est_recommande', 'apercu_image'
    ]
    list_filter = ['est_actif', 'type_assurance', 'est_populaire', 'est_nouveau', 'est_recommande']
    search_fields = ['nom', 'description']
    list_editable = ['est_actif', 'est_populaire', 'est_nouveau', 'est_recommande']
    readonly_fields = ['created_at', 'apercu_image']
    fieldsets = (
        ('Informations générales', {
            'fields': ('nom', 'type_assurance', 'description', 'image', 'apercu_image')
        }),
        ('Tarifs et garanties', {
            'fields': ('prime_mensuelle', 'capital_garanti', 'duree_mois')
        }),
        ('Badges et mise en avant', {
            'fields': ('est_populaire', 'est_nouveau', 'est_recommande')
        }),
        ('Statut', {
            'fields': ('est_actif', 'created_at')
        }),
    )
    
    def apercu_image(self, obj):
        if obj.image:
            from django.utils.html import format_html
            return format_html('<img src="{}" style="max-height: 60px; border-radius: 8px;" />', obj.image.url)
        return "Aucune image"
    apercu_image.short_description = "Aperçu de l'image"


@admin.register(Souscription)
class SouscriptionAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'numero_police', 'client', 'produit', 'statut', 
        'date_souscription', 'date_expiration', 'notification_envoyee'
    ]
    list_filter = ['statut', 'date_souscription', 'notification_envoyee']
    search_fields = ['numero_police', 'client__username', 'client__email', 'produit__nom']
    readonly_fields = ['numero_police', 'date_souscription']
    list_editable = ['statut', 'notification_envoyee']
    fieldsets = (
        ('Police', {
            'fields': ('numero_police', 'client', 'produit')
        }),
        ('Période', {
            'fields': ('date_souscription', 'date_expiration')
        }),
        ('Statut', {
            'fields': ('statut', 'notification_envoyee')
        }),
    )