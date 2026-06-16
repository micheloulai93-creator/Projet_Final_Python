from django.urls import path
from . import views

app_name = 'assurances'

urlpatterns = [
    # URLs pour les templates HTML
    path('', views.mes_assurances, name='mes_assurances'),
    path('souscrire/<int:id>/', views.souscription_assurance, name='souscription_assurance'),
    path('annuler/<int:souscription_id>/', views.annuler_souscription, name='annuler_souscription'),
    
    # URLs pour l'API REST
    path('api/produits/', views.ProduitListView.as_view(), name='api_produits'),
    path('api/produits/<int:pk>/', views.ProduitDetailView.as_view(), name='api_produit_detail'),
    path('api/souscriptions/', views.SouscriptionListCreateView.as_view(), name='api_souscriptions'),
    path('api/souscriptions/<int:pk>/', views.SouscriptionDetailView.as_view(), name='api_souscription_detail'),
    path('api/souscriptions-expirant/', views.souscriptions_expirant, name='api_souscriptions_expirant'),
]