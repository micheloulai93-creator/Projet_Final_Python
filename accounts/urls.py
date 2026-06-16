from django.urls import path
from .views import (
    RegisterView, 
    CustomTokenObtainPairView, 
    ProfileView, 
    UserListView,
    LoginPageView,
    liste_agents,
    stats_agents,
    profil_utilisateur,
    mise_a_jour_profil,
    update_online_status,
    change_password
)
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    # Pages web
    path('login/', LoginPageView.as_view(), name='login'),
    
    # API Authentication
    path('api/register/', RegisterView.as_view(), name='api_register'),
    path('api/token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/profile/', ProfileView.as_view(), name='api_profile'),
    path('api/users/', UserListView.as_view(), name='api_users'),
    
    # API pour dashboard admin
    path('api/agents/', liste_agents, name='api_agents'),
    path('api/agents/stats/', stats_agents, name='api_agents_stats'),
    path('api/profil/', profil_utilisateur, name='api_profil'),
    
    # API profil utilisateur - SANS le préfixe api/ supplémentaire
    path('profil/update/', mise_a_jour_profil, name='api_profil_update'),
    path('change-password/', change_password, name='change_password'),
    
    # API statut en ligne
    path('online-status/', update_online_status, name='update_online_status'),
]