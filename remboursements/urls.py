from django.urls import path
from .views import (
    PaiementListCreateView, 
    PaiementDetailView, 
    echeances_client, 
    echeances_alertes,
    enregistrer_paiement
)

urlpatterns = [
    # API REST
    path('paiements/', PaiementListCreateView.as_view(), name='paiement_list'),
    path('paiements/<int:pk>/', PaiementDetailView.as_view(), name='paiement_detail'),
    path('echeances/', echeances_client, name='echeances_client'),
    path('echeances/alertes/', echeances_alertes, name='echeances_alertes'),
    
    # Interface web pour l'agent
    path('enregistrer-paiement/<int:echeance_id>/', enregistrer_paiement, name='enregistrer_paiement'),
]