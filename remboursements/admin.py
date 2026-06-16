from django.contrib import admin
from .models import Paiement


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'echeance', 'agent', 'montant_paye', 'mode_paiement', 
        'penalite', 'date_paiement'
    ]
    list_filter = ['mode_paiement', 'date_paiement']
    search_fields = ['echeance__id', 'agent__username', 'reference_transaction']
    readonly_fields = ['date_paiement', 'penalite']
    fieldsets = (
        ('Informations paiement', {
            'fields': ('echeance', 'agent', 'montant_paye')
        }),
        ('Détails paiement', {
            'fields': ('mode_paiement', 'reference_transaction', 'penalite', 'note')
        }),
        ('Statut', {
            'fields': ('date_paiement',)
        }),
    )