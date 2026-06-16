from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # API Stats
    path('stats/', views.dashboard_stats, name='dashboard-stats'),
    path('agent/stats/', views.agent_stats, name='agent-stats'),
    path('admin/stats/', views.admin_stats, name='admin-stats'),
    
    # Vues agent
    path('agent/', views.agent_dashboard, name='agent_dashboard'),
    path('agent/demandes/', views.agent_demandes, name='agent_demandes'),
    path('agent/remboursements/', views.agent_remboursements, name='agent_remboursements'),
    path('agent/assurances/', views.agent_assurances, name='agent_assurances'),
    path('agent/clients/', views.agent_clients, name='agent_clients'),
    path('agent/clients/<int:client_id>/historique/', views.agent_client_historique, name='client_historique'),
    
    # Export Excel
    path('export/demandes/', views.export_demandes_excel, name='export_demandes'),
    path('export/remboursements/', views.export_remboursements_excel, name='export_remboursements'),
]