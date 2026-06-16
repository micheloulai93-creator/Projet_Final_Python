from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from decimal import Decimal
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Q
from .models import DemandeMicrocredit, Echeance
from .serializers import DemandeMicrocreditSerializer, ChangerStatutSerializer, EcheanceSerializer


class IsAgentOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        allowed = request.user.role in ['agent', 'admin']
        return allowed


class DemandeListCreateView(generics.ListCreateAPIView):
    serializer_class = DemandeMicrocreditSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return DemandeMicrocredit.objects.all()
        return DemandeMicrocredit.objects.filter(client=user)


class DemandeDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = DemandeMicrocreditSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['agent', 'admin']:
            return DemandeMicrocredit.objects.all()
        return DemandeMicrocredit.objects.filter(client=user)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def changer_statut(request, pk):
    """Change le statut d'une demande de crédit"""
    
    print(f"\n=== CHANGER STATUT ===")
    print(f"Utilisateur: {request.user.username}")
    print(f"Rôle: {request.user.role}")
    print(f"Demande ID: {pk}")
    
    if request.user.role not in ['agent', 'admin']:
        print(f"❌ Accès refusé pour {request.user.role}")
        return Response({'error': 'Non autorisé - Seuls les agents peuvent modifier le statut'}, status=403)
    
    try:
        demande = DemandeMicrocredit.objects.get(pk=pk)
    except DemandeMicrocredit.DoesNotExist:
        print(f"❌ Demande {pk} non trouvée")
        return Response({'error': 'Demande introuvable'}, status=404)
    
    nouveau_statut = request.data.get('statut')
    if not nouveau_statut:
        return Response({'error': 'Statut requis'}, status=400)
    
    print(f"Ancien statut: {demande.statut}")
    print(f"Nouveau statut: {nouveau_statut}")
    
    demande.statut = nouveau_statut
    
    if nouveau_statut == 'approuvee':
        montant_approuve = request.data.get('montant_approuve', demande.montant_demande)
        demande.montant_approuve = montant_approuve
        demande.agent = request.user
        demande.taux_interet = request.data.get('taux_interet', 12.0)
        
    elif nouveau_statut == 'en_analyse':
        demande.agent = request.user
        
    elif nouveau_statut == 'rejetee':
        commentaire = request.data.get('commentaire_agent', '')
        if commentaire:
            demande.commentaire_agent = commentaire
            
    elif nouveau_statut == 'decaissee':
        demande.date_decaissement = date.today()
    
    demande.save()
    print(f"✅ Statut mis à jour: {demande.statut}")
    
    if demande.statut == 'approuvee' and demande.montant_approuve:
        _generer_echeancier(demande)
        print(f"✅ Échéancier généré pour la demande {demande.id}")
        
        from notifications.models import Notification
        Notification.objects.create(
            destinataire=demande.client,
            type_notification='credit_statut',
            titre="✅ Crédit approuvé",
            message=f"Votre demande de crédit de {demande.montant_approuve} FCFA a été approuvée.",
            est_lu=False,
            lien=f"/suivi-dossier/{demande.id}/"
        )
    
    return Response({
        'status': 'ok',
        'statut': demande.statut,
        'demande_id': demande.id
    })


def _generer_echeancier(demande):
    """Génère l'échéancier de remboursement"""
    Echeance.objects.filter(demande=demande).delete()
    
    montant = float(demande.montant_approuve)
    taux_mensuel = float(demande.taux_interet) / 100 / 12
    duree = demande.duree_mois
    
    if taux_mensuel > 0:
        mensualite = montant * (taux_mensuel * (1 + taux_mensuel) ** duree) / ((1 + taux_mensuel) ** duree - 1)
    else:
        mensualite = montant / duree
    
    date_debut = date.today()
    for i in range(1, duree + 1):
        date_ech = date_debut + relativedelta(months=i)
        Echeance.objects.create(
            demande=demande,
            numero=i,
            montant_du=round(mensualite, 2),
            date_echeance=date_ech,
        )
    
    print(f"  - {duree} échéances créées")


def verifier_echeances_imminentes():
    """Vérifie les échéances dans 3 jours et notifie les agents"""
    from notifications.models import Notification
    from accounts.models import User
    
    date_echeance = date.today() + timedelta(days=3)
    
    echeances = Echeance.objects.filter(
        statut='en_attente',
        date_echeance=date_echeance
    ).select_related('demande__client')
    
    count = 0
    for echeance in echeances:
        for agent in User.objects.filter(role='agent'):
            Notification.objects.create(
                destinataire=agent,
                type_notification='echeance',
                titre="📅 Échéance imminente",
                message=f"Client {echeance.demande.client.get_full_name()} - Échéance #{echeance.numero} de {echeance.montant_du:,.0f} FCFA à encaisser le {echeance.date_echeance.strftime('%d/%m/%Y')}",
                est_lu=False,
                lien=f"/agent/remboursements/"
            )
        count += 1
        print(f"📧 Notification échéance envoyée pour {echeance.demande.client.get_full_name()}")
    
    return count


# ==================== VUES POUR LE CLIENT ====================

@login_required
def demande_credit_view(request):
    """Formulaire de demande de crédit pour les clients"""
    
    if request.method == 'POST':
        montant = request.POST.get('montant')
        duree_mois = request.POST.get('duree_mois')
        motif = request.POST.get('motif')
        
        if not montant or not duree_mois:
            messages.error(request, 'Veuillez remplir tous les champs obligatoires')
            return redirect('demande_credit')
        
        try:
            duree_mois = int(duree_mois)
        except ValueError:
            messages.error(request, 'Durée invalide')
            return redirect('demande_credit')
        
        demande = DemandeMicrocredit.objects.create(
            client=request.user,
            montant_demande=montant,
            duree_mois=duree_mois,
            motif=motif,
            statut='soumise'
        )
        
        if 'piece_justificative' in request.FILES:
            demande.piece_justificative = request.FILES['piece_justificative']
        
        demande.calculer_score_eligibilite()
        demande.save()
        
        score_msg = f"Score d'éligibilité : {demande.score_eligibilite}/100"
        messages.success(request, f'✅ Votre demande de crédit a été soumise avec succès ! Référence : #{demande.id}. {score_msg}')
        
        from accounts.models import User
        from notifications.models import Notification
        for agent in User.objects.filter(role='agent'):
            Notification.objects.create(
                destinataire=agent,
                type_notification='credit_statut',
                titre="📝 Nouvelle demande de crédit",
                message=f"{request.user.first_name} {request.user.last_name} a fait une demande de {montant} FCFA",
                est_lu=False,
                lien=f"/agent/"
            )
        
        return redirect('dashboard_client')
    
    return render(request, 'demande_credit.html')  # ← CHANGÉ


@login_required
def mes_demandes_credit(request):
    """Affiche toutes les demandes de crédit du client connecté"""
    
    demandes = DemandeMicrocredit.objects.filter(client=request.user).order_by('-date_soumission')
    
    for demande in demandes:
        montant = float(demande.montant_approuve or demande.montant_demande)
        taux_mensuel = float(demande.taux_interet or 12) / 100 / 12
        duree = demande.duree_mois
        
        if taux_mensuel > 0 and duree > 0:
            mensualite = montant * (taux_mensuel * (1 + taux_mensuel) ** duree) / ((1 + taux_mensuel) ** duree - 1)
            demande.mensualite = round(mensualite, 0)
        else:
            demande.mensualite = round(montant / duree, 0) if duree > 0 else 0
        
        demande.reference = f"COF-{demande.id:05d}"
    
    total_demandes = demandes.count()
    demandes_encours = demandes.filter(statut__in=['soumise', 'en_analyse']).count()
    demandes_approuvees = demandes.filter(statut__in=['approuvee', 'decaissee']).count()
    demandes_rejetees = demandes.filter(statut='rejetee').count()
    
    paginator = Paginator(demandes, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'demandes': page_obj,
        'total_demandes': total_demandes,
        'demandes_encours': demandes_encours,
        'demandes_approuvees': demandes_approuvees,
        'demandes_rejetees': demandes_rejetees,
    }
    
    return render(request, 'mes_demandes_credit.html', context)  # ← CHANGÉ


@login_required
def suivi_dossier(request, id):
    """Page de suivi d'une demande de crédit"""
    
    try:
        demande = DemandeMicrocredit.objects.get(id=id, client=request.user)
    except DemandeMicrocredit.DoesNotExist:
        messages.error(request, "Demande introuvable")
        return redirect('dashboard_client')
    
    echeances = Echeance.objects.filter(demande=demande).order_by('date_echeance')
    
    montant = float(demande.montant_approuve or demande.montant_demande)
    taux_mensuel = float(demande.taux_interet or 12) / 100 / 12
    duree = demande.duree_mois
    
    if taux_mensuel > 0:
        mensualite = montant * (taux_mensuel * (1 + taux_mensuel) ** duree) / ((1 + taux_mensuel) ** duree - 1)
    else:
        mensualite = montant / duree
    
    total_a_payer = mensualite * duree
    interets = total_a_payer - montant
    
    context = {
        'demande': demande,
        'echeances': echeances,
        'mensualite': round(mensualite, 2),
        'total_a_payer': round(total_a_payer, 2),
        'interets': round(interets, 2),
    }
    
    return render(request, 'suivi_dossier.html', context)  # ← CHANGÉ


# ==================== VUES POUR L'AGENT ====================

@login_required
def agent_demandes(request):
    """Page des demandes de crédit pour l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('agent_dashboard')
    
    demandes = DemandeMicrocredit.objects.all().select_related('client', 'agent').order_by('-date_soumission')
    
    stats = {
        'total': demandes.count(),
        'soumises': demandes.filter(statut='soumise').count(),
        'en_analyse': demandes.filter(statut='en_analyse').count(),
        'approuvees': demandes.filter(statut='approuvee').count(),
        'rejetees': demandes.filter(statut='rejetee').count(),
        'decaissees': demandes.filter(statut='decaissee').count(),
    }
    
    context = {'demandes': demandes, 'stats': stats}
    return render(request, 'agent_demandes.html', context)  # ← CHANGÉ


@login_required
def agent_remboursements(request):
    """Page des remboursements pour l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('agent_dashboard')
    
    echeances = Echeance.objects.all().select_related('demande__client').order_by('date_echeance')
    now = date.today()
    
    total_attente = echeances.filter(statut='en_attente').count()
    total_payes = echeances.filter(statut='payee').count()
    total_retard = echeances.filter(statut='en_attente', date_echeance__lt=now).count()
    total_montant = echeances.filter(statut='en_attente').aggregate(total=Sum('montant_du'))['total'] or 0
    
    stats = {
        'total_attente': total_attente,
        'total_payes': total_payes,
        'total_retard': total_retard,
        'total_montant': total_montant,
    }
    
    context = {'echeances': echeances, 'stats': stats, 'now': now}
    return render(request, 'agent_remboursements.html', context)  # ← CHANGÉ


@login_required
def agent_clients(request):
    """Page des clients pour l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('agent_dashboard')
    
    from accounts.models import User
    
    clients = User.objects.filter(role='client').order_by('-date_joined')
    total_clients = clients.count()
    clients_actifs = clients.filter(demandes_credit__statut='decaissee').distinct().count()
    debut_mois = date.today().replace(day=1)
    nouveaux_mois = clients.filter(date_joined__date__gte=debut_mois).count()
    regions = clients.exclude(region__isnull=True).exclude(region='').values_list('region', flat=True).distinct()
    
    stats = {
        'total_clients': total_clients,
        'clients_actifs': clients_actifs,
        'nouveaux_mois': nouveaux_mois,
        'total_regions': len(regions),
    }
    
    context = {'clients': clients, 'stats': stats, 'regions': regions}
    return render(request, 'agent_clients.html', context)  # ← CHANGÉ


@login_required
def agent_assurances(request):
    """Page des assurances pour l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('agent_dashboard')
    
    from assurances.models import Souscription
    
    souscriptions = Souscription.objects.all().select_related('client', 'produit').order_by('-date_souscription')
    total = souscriptions.count()
    actives = souscriptions.filter(statut='active').count()
    expirees = souscriptions.filter(statut='expiree').count()
    total_prime = souscriptions.filter(statut='active').aggregate(total=Sum('produit__prime_mensuelle'))['total'] or 0
    
    stats = {
        'total': total,
        'actives': actives,
        'expirees': expirees,
        'total_prime': total_prime,
    }
    
    context = {'souscriptions': souscriptions, 'stats': stats}
    return render(request, 'agent_assurances.html', context)  # ← CHANGÉ


@login_required
def agent_client_historique(request, client_id):
    """Historique complet d'un client"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('agent_dashboard')
    
    from accounts.models import User
    from assurances.models import Souscription
    from django.shortcuts import get_object_or_404
    
    client = get_object_or_404(User, id=client_id, role='client')
    demandes = DemandeMicrocredit.objects.filter(client=client).order_by('-date_soumission')
    souscriptions = Souscription.objects.filter(client=client).order_by('-date_souscription')
    paiements = Echeance.objects.filter(demande__client=client, statut='payee').order_by('-date_paiement')
    
    context = {
        'client': client,
        'demandes': demandes,
        'souscriptions': souscriptions,
        'paiements': paiements,
    }
    return render(request, 'agent_client_historique.html', context)  # ← CHANGÉ