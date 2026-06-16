from django.views.generic import TemplateView
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LogoutView
from accounts.views import LoginPageView
from credits import views as credits_views
from assurances import views as assurances_views
from dashboard import views as dashboard_views
from credits.views import suivi_dossier
from remboursements.views import historique_paiements
from notifications.views import notifications_list

urlpatterns = [
    # ==================== ADMIN & AUTH ====================
    path('admin/', admin.site.urls),
    
    # Login & Logout
    path('login/', LoginPageView.as_view(), name='login'),
    path('accounts/login/', LoginPageView.as_view(), name='login_redirect'),
    path('logout/', LogoutView.as_view(next_page='/login/'), name='logout'),
    
    # ==================== API REST ====================
    path('api/auth/', include('accounts.urls')),
    path('api/credits/', include('credits.urls')),
    path('api/remboursements/', include('remboursements.urls')),
    path('api/assurances/', include('assurances.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/dashboard/', include('dashboard.urls')),
    path('api/chat/', include('chat.urls')),
    
    # ==================== DOCUMENTATION API ====================
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # ==================== TEMPLATES CLIENTS ====================
    path('', login_required(dashboard_views.dashboard_client), name='accueil'),
    path('dashboard/', login_required(dashboard_views.dashboard_client), name='dashboard_client'),
    
    # Crédits
    path('nouveau-credit/', login_required(credits_views.demande_credit_view), name='demande_credit'),
    path('historique-paiements/', login_required(historique_paiements), name='historique_paiements'),
    path('suivi-dossier/<int:id>/', login_required(suivi_dossier), name='suivi_dossier'),
    
    # Assurances
    path('mes-assurances/', login_required(assurances_views.mes_assurances), name='mes_assurances'),
    path('souscrire-assurance/<int:id>/', login_required(assurances_views.souscription_assurance), name='souscription_assurance'),
    
    # Support
    path('chat/', login_required(TemplateView.as_view(template_name='chat.html')), name='chat_support'),
    
    # Notifications & Profil
    path('notifications/', login_required(notifications_list), name='notifications'),
    path('profil/', login_required(TemplateView.as_view(template_name='profil.html')), name='profil'),
    
    # ==================== TEMPLATES AGENT ====================
    path('agent/', login_required(dashboard_views.agent_dashboard), name='agent_dashboard'),
    path('agent/dashboard/', login_required(dashboard_views.dashboard_agent), name='dashboard_agent'),
    path('agent/demandes/', login_required(dashboard_views.agent_demandes), name='agent_demandes'),
    path('agent/remboursements/', login_required(dashboard_views.agent_remboursements), name='agent_remboursements'),
    path('agent/assurances/', login_required(dashboard_views.agent_assurances), name='agent_assurances'),
    path('agent/clients/', login_required(dashboard_views.agent_clients), name='agent_clients'),
    path('agent/clients/<int:client_id>/historique/', login_required(dashboard_views.agent_client_historique), name='client_historique'),  # ← CORRIGÉ
    
    # Export Excel
    path('export/demandes/', login_required(dashboard_views.export_demandes_excel), name='export_demandes'),
    path('export/remboursements/', login_required(dashboard_views.export_remboursements_excel), name='export_remboursements'),
    
    # Admin
    path('admin-dashboard/', login_required(dashboard_views.dashboard_admin), name='dashboard_admin'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT if hasattr(settings, 'STATIC_ROOT') else settings.STATIC_URL)