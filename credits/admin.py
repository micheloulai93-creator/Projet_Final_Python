from django.contrib import admin
from .models import DemandeMicrocredit, Echeance


@admin.register(DemandeMicrocredit)
class DemandeMicrocreditAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'client', 'montant_demande', 'montant_approuve', 
        'statut', 'duree_mois', 'type_remboursement', 'date_soumission', 'agent'
    ]
    list_filter = ['statut', 'type_remboursement', 'date_soumission', 'duree_mois']
    search_fields = ['client__username', 'client__email', 'motif']
    list_editable = ['statut', 'montant_approuve', 'agent']
    readonly_fields = ['date_soumission', 'date_mise_a_jour', 'score_eligibilite']
    fieldsets = (
        ('Informations client', {
            'fields': ('client', 'agent')
        }),
        ('Demande', {
            'fields': ('montant_demande', 'montant_approuve', 'duree_mois', 'type_remboursement', 'motif')
        }),
        ('Évaluation', {
            'fields': ('score_eligibilite', 'taux_interet', 'commentaire_agent')
        }),
        ('Documents', {
            'fields': ('piece_justificative',)
        }),
        ('Statut', {
            'fields': ('statut', 'date_soumission', 'date_mise_a_jour', 'date_decaissement')
        }),
    )


@admin.register(Echeance)
class EcheanceAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'demande', 'numero', 'montant_du', 'montant_total_du', 
        'statut', 'date_echeance', 'date_paiement', 'penalite'
    ]
    list_filter = ['statut', 'date_echeance']
    search_fields = ['demande__client__username', 'demande__id']
    list_editable = ['statut']
    readonly_fields = ['numero', 'penalite', 'montant_total_du']