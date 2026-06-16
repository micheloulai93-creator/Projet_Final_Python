from rest_framework import generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from datetime import date, timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.utils import timezone
from credits.models import Echeance, DemandeMicrocredit
from .models import Paiement
from .serializers import PaiementSerializer
from credits.serializers import EcheanceSerializer
from notifications.models import Notification


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.role in ['agent', 'admin']


class PaiementListCreateView(generics.ListCreateAPIView):
    serializer_class = PaiementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Paiement.objects.all()
        return Paiement.objects.filter(echeance__demande__client=user)


class PaiementDetailView(generics.RetrieveAPIView):
    serializer_class = PaiementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return Paiement.objects.all()
        return Paiement.objects.filter(echeance__demande__client=user)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def echeances_client(request):
    user = request.user
    if user.role in ['agent', 'admin']:
        echeances = Echeance.objects.all()
    else:
        echeances = Echeance.objects.filter(demande__client=user)

    statut = request.query_params.get('statut')
    if statut:
        echeances = echeances.filter(statut=statut)

    serializer = EcheanceSerializer(echeances, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def echeances_alertes(request):
    """Échéances à J-3 et J+1"""
    aujourd_hui = date.today()
    j_moins_3 = aujourd_hui + timedelta(days=3)
    j_plus_1 = aujourd_hui - timedelta(days=1)

    user = request.user
    if user.role in ['agent', 'admin']:
        qs = Echeance.objects.filter(statut='en_attente')
    else:
        qs = Echeance.objects.filter(demande__client=user, statut='en_attente')

    alertes = qs.filter(
        date_echeance__in=[j_moins_3, aujourd_hui, j_plus_1]
    )
    serializer = EcheanceSerializer(alertes, many=True)
    return Response({
        'count': alertes.count(),
        'alertes': serializer.data
    })


# ==================== VUES POUR TEMPLATES HTML ====================

def is_agent_or_admin_user(user):
    return user.role in ['agent', 'admin']


@login_required
@user_passes_test(is_agent_or_admin_user)
def enregistrer_paiement(request, echeance_id):
    """Interface pour enregistrer un paiement par un agent"""
    
    echeance = get_object_or_404(Echeance, id=echeance_id)
    
    # Vérifier que l'échéance n'est pas déjà payée
    if echeance.statut == 'payee':
        messages.warning(request, "Cette échéance a déjà été payée.")
        return redirect('dashboard_agent')
    
    if request.method == 'POST':
        mode_paiement = request.POST.get('mode_paiement')
        reference = request.POST.get('reference')
        montant_recu = request.POST.get('montant_recu')
        
        if not mode_paiement:
            messages.error(request, "Veuillez sélectionner un moyen de paiement.")
            return render(request, 'enregistrer_paiement.html', {'echeance': echeance})
        
        # Convertir le montant reçu
        try:
            montant_recu = float(montant_recu) if montant_recu else float(echeance.montant_du)
        except ValueError:
            montant_recu = float(echeance.montant_du)
        
        # Créer l'enregistrement de paiement
        paiement = Paiement.objects.create(
            echeance=echeance,
            agent=request.user,
            montant_paye=montant_recu,
            mode_paiement=mode_paiement,
            reference_transaction=reference or '',
        )
        
        # La méthode save() du modèle Paiement mettra automatiquement à jour l'échéance
        
        # ==================== NOTIFICATION AU CLIENT ====================
        Notification.objects.create(
            destinataire=echeance.demande.client,
            type_notification='paiement',
            titre="💰 Paiement enregistré",
            message=f"Votre paiement de {montant_recu:,.0f} FCFA pour l'échéance #{echeance.numero} du crédit #{echeance.demande.id} a été enregistré avec succès.",
            est_lu=False,
            lien="/historique-paiements/"
        )
        
        # ==================== VÉRIFIER SI CRÉDIT REMBOURSÉ ====================
        verifier_credit_rembourse(echeance.demande)
        
        messages.success(request, f"Paiement de {montant_recu:,.0f} FCFA enregistré avec succès")
        return redirect('dashboard_agent')
    
    return render(request, 'enregistrer_paiement.html', {'echeance': echeance})


@login_required
def historique_paiements(request):
    """Page d'historique des paiements pour le client"""
    
    user = request.user
    
    # Récupérer toutes les échéances du client
    echeances = Echeance.objects.filter(
        demande__client=user
    ).order_by('-date_echeance')
    
    # Récupérer les paiements
    paiements = Paiement.objects.filter(
        echeance__demande__client=user
    ).order_by('-date_paiement')
    
    # Calculer les totaux
    total_paye = sum(float(e.montant_du) for e in echeances if e.statut == 'payee')
    reste_a_payer = sum(float(e.montant_du) for e in echeances if e.statut != 'payee')
    
    context = {
        'echeances': echeances,
        'paiements': paiements,
        'total_paye': total_paye,
        'reste_a_payer': reste_a_payer,
        'today': timezone.now().date(),
    }
    
    return render(request, 'historique_paiements.html', context)


# ==================== FONCTIONS UTILITAIRES ====================

def verifier_credit_rembourse(demande):
    """Vérifie si toutes les échéances du crédit sont payées et met à jour le statut"""
    
    echeances = Echeance.objects.filter(demande=demande)
    toutes_payees = all(e.statut == 'payee' for e in echeances)
    
    if toutes_payees and demande.statut != 'remboursee':
        demande.statut = 'remboursee'
        demande.save()
        
        print(f"✅ Crédit #{demande.id} marqué comme remboursé")
        
        # Notification au client
        Notification.objects.create(
            destinataire=demande.client,
            type_notification='credit_statut',
            titre="🎉 Crédit remboursé",
            message=f"Félicitations ! Votre crédit de {demande.montant_approuve:,.0f} FCFA est entièrement remboursé.",
            est_lu=False,
            lien=f"/suivi-dossier/{demande.id}/"
        )
        
        return True
    return False