from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from decimal import Decimal
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import ProduitAssurance, Souscription
from .serializers import ProduitAssuranceSerializer, SouscriptionSerializer


# ==================== API REST ====================

class ProduitListView(generics.ListCreateAPIView):
    queryset = ProduitAssurance.objects.filter(est_actif=True)
    serializer_class = ProduitAssuranceSerializer
    permission_classes = [permissions.IsAuthenticated]


class ProduitDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = ProduitAssurance.objects.all()
    serializer_class = ProduitAssuranceSerializer
    permission_classes = [permissions.IsAuthenticated]


class SouscriptionListCreateView(generics.ListCreateAPIView):
    serializer_class = SouscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Souscription.objects.all()
        return Souscription.objects.filter(client=user)


class SouscriptionDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = SouscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Souscription.objects.all()
        return Souscription.objects.filter(client=user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def souscriptions_expirant(request):
    """Souscriptions expirant dans les 15 prochains jours"""
    dans_15_jours = date.today() + timedelta(days=15)
    user = request.user

    if user.role in ['agent', 'admin']:
        qs = Souscription.objects.filter(statut='active')
    else:
        qs = Souscription.objects.filter(client=user, statut='active')

    expirant = qs.filter(date_expiration__lte=dans_15_jours)
    serializer = SouscriptionSerializer(expirant, many=True)
    return Response({'count': expirant.count(), 'souscriptions': serializer.data})


# ==================== VUES POUR TEMPLATES HTML ====================

@login_required
def mes_assurances(request):
    """Page affichant les produits disponibles et les souscriptions actives du client"""
    
    # Récupérer tous les produits actifs avec leurs images
    produits = ProduitAssurance.objects.filter(est_actif=True)
    
    # Enrichir les produits avec l'URL de l'image et les badges
    produits_data = []
    for p in produits:
        produits_data.append({
            'id': p.id,
            'nom': p.nom,
            'type_assurance': p.type_assurance,
            'description': p.description,
            'prime_mensuelle': int(p.prime_mensuelle),
            'capital_garanti': int(p.capital_garanti),
            'duree_mois': p.duree_mois,
            'image_url': p.image.url if p.image else '/static/images/assurance-default.jpg',
            'est_populaire': getattr(p, 'est_populaire', False),
            'est_nouveau': getattr(p, 'est_nouveau', False),
            'est_recommande': getattr(p, 'est_recommande', False),
        })
    
    # Récupérer les souscriptions actives du client
    souscriptions = Souscription.objects.filter(
        client=request.user, 
        statut='active'
    ).select_related('produit')
    
    # Enrichir les souscriptions avec les données calculées
    souscriptions_actives = []
    for s in souscriptions:
        jours_restants = (s.date_expiration - date.today()).days
        total_jours = (s.date_expiration - s.date_souscription).days
        jours_ecoules = (date.today() - s.date_souscription).days
        pourcentage = 0
        if total_jours > 0:
            pourcentage = int((jours_ecoules / total_jours) * 100)
            if pourcentage > 100:
                pourcentage = 100
        
        couleur = 'green'
        if jours_restants <= 15:
            couleur = 'warn'
        if jours_restants <= 7:
            couleur = 'danger'
        
        souscriptions_actives.append({
            'id': s.id,
            'produit_id': s.produit.id,
            'produit_nom': s.produit.nom,
            'prime_mensuelle': int(s.produit.prime_mensuelle),
            'capital_garanti': int(s.produit.capital_garanti or s.produit.prime_mensuelle),
            'date_debut': s.date_souscription,
            'date_expiration': s.date_expiration,
            'jours_restants': jours_restants,
            'pourcentage': pourcentage,
            'couleur': couleur,
            'numero_police': s.numero_police,
        })
    
    context = {
        'produits': produits_data,
        'souscriptions_actives': souscriptions_actives,
    }
    
    return render(request, 'mes_assurances.html', context)


@login_required
def souscription_assurance(request, id):
    """Souscrire à une assurance"""
    produit = get_object_or_404(ProduitAssurance, id=id, est_actif=True)
    
    if request.method == 'POST':
        existe_deja = Souscription.objects.filter(
            client=request.user,
            produit=produit,
            statut='active'
        ).exists()
        
        if existe_deja:
            messages.warning(request, f"Vous avez déjà une souscription active à {produit.nom}")
            return redirect('mes_assurances')
        
        date_debut = date.today()
        date_fin = date_debut + relativedelta(months=produit.duree_mois)
        
        souscription = Souscription.objects.create(
            client=request.user,
            produit=produit,
            statut='active',
            date_souscription=date_debut,
            date_expiration=date_fin,
        )
        
        from notifications.models import Notification
        Notification.objects.create(
            destinataire=request.user,
            type_notification='assurance',
            titre="✅ Assurance souscrite",
            message=f"Félicitations ! Vous êtes maintenant assuré(e) avec {produit.nom}",
            est_lu=False,
            lien=f"/mes-assurances/"
        )
        
        messages.success(request, f'✅ Félicitations ! Vous êtes maintenant assuré(e) avec {produit.nom}')
        messages.info(request, f'Votre numéro de police : {souscription.numero_police}')
        return redirect('mes_assurances')
    
    context = {
        'produit': {
            'id': produit.id,
            'nom': produit.nom,
            'description': produit.description,
            'prime_mensuelle': produit.prime_mensuelle,
            'capital_garanti': produit.capital_garanti,
            'duree_mois': produit.duree_mois,
            'image_url': produit.image.url if produit.image else '/static/images/assurance-default.jpg',
        }
    }
    return render(request, 'souscription_assurance.html', context)


@login_required
def annuler_souscription(request, souscription_id):
    """Annuler une souscription"""
    souscription = get_object_or_404(
        Souscription, 
        id=souscription_id, 
        client=request.user,
        statut='active'
    )
    
    souscription.statut = 'resiliee'
    souscription.save()
    
    messages.info(request, "Votre souscription a été résiliée.")
    return redirect('mes_assurances')


# ==================== NOTIFICATION EXPIRATION ASSURANCE ====================

def verifier_assurances_expiration():
    """Vérifie les assurances qui expirent dans 15 jours et notifie le client"""
    from notifications.models import Notification
    
    date_limite = date.today() + timedelta(days=15)
    
    souscriptions = Souscription.objects.filter(
        statut='active',
        date_expiration__lte=date_limite,
        notification_envoyee=False
    ).select_related('client', 'produit')
    
    count = 0
    for souscription in souscriptions:
        jours_restants = (souscription.date_expiration - date.today()).days
        
        Notification.objects.create(
            destinataire=souscription.client,
            type_notification='expiration',
            titre="⚠️ Votre assurance expire bientôt",
            message=f"Votre assurance {souscription.produit.nom} expire dans {jours_restants} jours (le {souscription.date_expiration.strftime('%d/%m/%Y')}). Pensez à renouveler !",
            est_lu=False,
            lien=f"/mes-assurances/"
        )
        
        souscription.notification_envoyee = True
        souscription.save()
        count += 1
    
    return count