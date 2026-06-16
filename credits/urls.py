from django.urls import path
from . import views

urlpatterns = [
    # URLs API
    path('api/demandes/', views.DemandeListCreateView.as_view(), name='demande_list'),
    path('api/demandes/<int:pk>/', views.DemandeDetailView.as_view(), name='demande_detail'),
    path('api/demandes/<int:pk>/statut/', views.changer_statut, name='changer_statut'),
    
    # URLs client
    path('nouvelle/', views.demande_credit_view, name='demande_credit'),
    path('mes-demandes/', views.mes_demandes_credit, name='mes_demandes_credit'),
    path('suivi/<int:id>/', views.suivi_dossier, name='suivi_demande'),
    
    # URLs agent
    path('agent/demandes/', views.agent_demandes, name='agent_demandes'),
    path('agent/remboursements/', views.agent_remboursements, name='agent_remboursements'),
    path('agent/clients/', views.agent_clients, name='agent_clients'),
    path('agent/assurances/', views.agent_assurances, name='agent_assurances'),
    path('agent/clients/<int:client_id>/historique/', views.agent_client_historique, name='client_historique'),
]