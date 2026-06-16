from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import user_passes_test
from datetime import date
from django.db import models
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from credits.models import DemandeMicrocredit, Echeance
from assurances.models import Souscription
from chat.models import Conversation, Message
from accounts.models import User


def is_admin(user):
    return user.role == 'admin'


def is_agent_or_admin(user):
    return user.role in ['agent', 'admin']


# ==================== API STATS ====================

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    """API pour les statistiques du dashboard"""
    user = request.user
    
    if user.role not in ['agent', 'admin']:
        return Response({'error': 'Non autorisé'}, status=403)
    
    demandes_attente = DemandeMicrocredit.objects.filter(statut='soumise').count()
    demandes_analyse = DemandeMicrocredit.objects.filter(statut='en_analyse').count()
    demandes_approuvees = DemandeMicrocredit.objects.filter(statut='approuvee').count()
    echeances_impayees = Echeance.objects.filter(statut='en_attente').count()
    assurances_actives = Souscription.objects.filter(statut='active').count()
    conversations_actives = Conversation.objects.filter(statut='active').count()
    
    return Response({
        'demandes_attente': demandes_attente,
        'demandes_analyse': demandes_analyse,
        'demandes_approuvees': demandes_approuvees,
        'echeances_impayees': echeances_impayees,
        'assurances_actives': assurances_actives,
        'conversations_actives': conversations_actives,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def agent_stats(request):
    """API pour les statistiques de l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return Response({'error': 'Non autorisé'}, status=403)
    
    demandes_attente = DemandeMicrocredit.objects.filter(statut='soumise').count()
    echeances_impayees = Echeance.objects.filter(statut='en_attente', date_echeance__lt=date.today()).count()
    messages_non_lus = Message.objects.filter(est_lu=False).exclude(expediteur=request.user).count()
    
    return Response({
        'demandes_attente': demandes_attente,
        'echeances_impayees': echeances_impayees,
        'messages_non_lus': messages_non_lus,
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def admin_stats(request):
    """API pour les statistiques du dashboard admin"""
    if request.user.role != 'admin':
        return Response({'error': 'Non autorisé'}, status=403)
    
    soumises = DemandeMicrocredit.objects.filter(statut='soumise').count()
    en_analyse = DemandeMicrocredit.objects.filter(statut='en_analyse').count()
    approuvees = DemandeMicrocredit.objects.filter(statut='approuvee').count()
    decaissees = DemandeMicrocredit.objects.filter(statut='decaissee').count()
    rejetees = DemandeMicrocredit.objects.filter(statut='rejetee').count()
    
    total = soumises + en_analyse + approuvees + decaissees + rejetees
    
    return Response({
        'soumises': soumises,
        'en_analyse': en_analyse,
        'approuvees': approuvees,
        'decaissees': decaissees,
        'rejetees': rejetees,
        'total': total
    })


# ==================== EXPORT EXCEL ====================

@login_required
def export_demandes_excel(request):
    """Exporte toutes les demandes de crédit en Excel"""
    
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Demandes de crédit"
    
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="16A34A", end_color="16A34A", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    headers = [
        'ID', 'Client', 'Email', 'Téléphone',
        'Montant demandé', 'Montant approuvé', 'Durée (mois)',
        'Motif', 'Statut', 'Score éligibilité',
        'Agent', 'Date soumission', 'Date décaissement'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    demandes = DemandeMicrocredit.objects.all().order_by('-date_soumission')
    
    for row, demande in enumerate(demandes, 2):
        ws.cell(row=row, column=1, value=demande.id)
        ws.cell(row=row, column=2, value=demande.client.get_full_name())
        ws.cell(row=row, column=3, value=demande.client.email)
        ws.cell(row=row, column=4, value=demande.client.telephone or '-')
        ws.cell(row=row, column=5, value=float(demande.montant_demande))
        ws.cell(row=row, column=6, value=float(demande.montant_approuve) if demande.montant_approuve else '-')
        ws.cell(row=row, column=7, value=demande.duree_mois)
        ws.cell(row=row, column=8, value=demande.motif)
        ws.cell(row=row, column=9, value=demande.get_statut_display())
        ws.cell(row=row, column=10, value=float(demande.score_eligibilite) if demande.score_eligibilite else '-')
        ws.cell(row=row, column=11, value=demande.agent.get_full_name() if demande.agent else '-')
        ws.cell(row=row, column=12, value=demande.date_soumission.strftime('%d/%m/%Y %H:%M'))
        ws.cell(row=row, column=13, value=demande.date_decaissement.strftime('%d/%m/%Y') if demande.date_decaissement else '-')
        
        for col in range(1, len(headers) + 1):
            ws.cell(row=row, column=col).border = thin_border
    
    for col in range(1, len(headers) + 1):
        max_length = 0
        column_letter = get_column_letter(col)
        for row in range(1, ws.max_row + 1):
            value = ws.cell(row=row, column=col).value
            if value:
                max_length = max(max_length, len(str(value)))
        adjusted_width = min(max_length + 2, 30)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="demandes_credit.xlsx"'
    wb.save(response)
    return response


@login_required
def export_remboursements_excel(request):
    """Exporte tous les remboursements en Excel"""
    
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Remboursements"
    
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="16A34A", end_color="16A34A", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    headers = [
        'ID', 'Client', 'Crédit ID', 'Échéance #',
        'Montant dû', 'Pénalité', 'Date échéance',
        'Date paiement', 'Statut', 'Mode paiement', 'Agent'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    echeances = Echeance.objects.filter(statut='payee').select_related('demande__client', 'demande')
    
    for row, echeance in enumerate(echeances, 2):
        ws.cell(row=row, column=1, value=echeance.id)
        ws.cell(row=row, column=2, value=echeance.demande.client.get_full_name())
        ws.cell(row=row, column=3, value=echeance.demande.id)
        ws.cell(row=row, column=4, value=echeance.numero)
        ws.cell(row=row, column=5, value=float(echeance.montant_du))
        ws.cell(row=row, column=6, value=float(echeance.penalite) if echeance.penalite else 0)
        ws.cell(row=row, column=7, value=echeance.date_echeance.strftime('%d/%m/%Y'))
        ws.cell(row=row, column=8, value=echeance.date_paiement.strftime('%d/%m/%Y') if echeance.date_paiement else '-')
        ws.cell(row=row, column=9, value='Payée')
        ws.cell(row=row, column=10, value=echeance.moyen_paiement or '-')
        ws.cell(row=row, column=11, value=echeance.demande.agent.get_full_name() if echeance.demande.agent else '-')
        
        for col in range(1, len(headers) + 1):
            ws.cell(row=row, column=col).border = thin_border
    
    for col in range(1, len(headers) + 1):
        max_length = 0
        column_letter = get_column_letter(col)
        for row in range(1, ws.max_row + 1):
            value = ws.cell(row=row, column=col).value
            if value:
                max_length = max(max_length, len(str(value)))
        adjusted_width = min(max_length + 2, 25)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename="remboursements.xlsx"'
    wb.save(response)
    return response


# ==================== DASHBOARD CLIENT ====================

@login_required
def dashboard_client(request):
    """Tableau de bord pour les clients"""
    
    user = request.user
    
    # Récupérer les demandes du client
    demandes_client = DemandeMicrocredit.objects.filter(client=user).order_by('-date_soumission')
    
    # Récupérer TOUS les crédits actifs (pas seulement le premier)
    credits_actifs = DemandeMicrocredit.objects.filter(
        client=user,
        statut__in=['approuvee', 'decaissee']
    )
    
    # Initialiser les totaux
    credit_actif_montant_total = 0
    pourcentage_rembourse_total = 0
    total_rembourse_total = 0
    reste_a_payer_total = 0
    mensualite_total = 0
    duree_credit_total = 0
    prochaine_echeance_obj = None  # Stocker l'objet date
    jours_restants = None
    
    for credit_actif in credits_actifs:
        credit_actif_montant = float(credit_actif.montant_approuve or credit_actif.montant_demande)
        duree_credit = credit_actif.duree_mois
        
        echeances = Echeance.objects.filter(demande=credit_actif)
        echeances_payees = echeances.filter(statut='payee')
        
        total_rembourse = sum(float(e.montant_du) for e in echeances_payees)
        reste_a_payer = sum(float(e.montant_du) for e in echeances if e.statut != 'payee')
        
        # Cumuler les totaux
        credit_actif_montant_total += credit_actif_montant
        total_rembourse_total += total_rembourse
        reste_a_payer_total += reste_a_payer
        duree_credit_total = max(duree_credit_total, duree_credit)
        
        # Calculer la mensualité moyenne
        if echeances.exists():
            mensualite = float(echeances.first().montant_du)
            mensualite_total += mensualite
        
        # Trouver la prochaine échéance (la plus proche parmi tous les crédits)
        prochaine = echeances.filter(statut='en_attente').order_by('date_echeance').first()
        if prochaine:
            if prochaine_echeance_obj is None or prochaine.date_echeance < prochaine_echeance_obj:
                prochaine_echeance_obj = prochaine.date_echeance
    
    # Calculer le pourcentage global de remboursement
    if credit_actif_montant_total > 0:
        pourcentage_rembourse_total = int((total_rembourse_total / credit_actif_montant_total) * 100)
    
    # Formater la prochaine échéance pour l'affichage
    prochaine_echeance_date = None
    if prochaine_echeance_obj:
        prochaine_echeance_date = prochaine_echeance_obj.strftime('%d %B %Y')
        jours_restants_val = (prochaine_echeance_obj - date.today()).days
        if jours_restants_val < 0:
            jours_restants = f"En retard de {abs(jours_restants_val)} jours"
        else:
            jours_restants = f"Dans {jours_restants_val} jours"
    
    # Récupérer les dernières transactions
    dernieres_transactions = []
    if credits_actifs.exists():
        paiements = Echeance.objects.filter(
            demande__client=user,
            statut='payee'
        ).order_by('-date_paiement')[:5]
        
        for p in paiements:
            dernieres_transactions.append({
                'libelle': f'Remboursement credit - Echeance #{p.numero}',
                'date': p.date_paiement.strftime('%d %B %Y') if p.date_paiement else 'Date inconnue',
                'montant': f"-{int(p.montant_du):,}".replace(',', ' '),
                'type': 'debit',
                'icon': '💰'
            })
    
    # Assurances actives
    assurances_actives = []
    souscriptions = Souscription.objects.filter(client=user, statut='active')
    
    for s in souscriptions:
        jours_restants_assurance = (s.date_expiration - date.today()).days
        pourcentage = 0
        if s.date_souscription and s.date_expiration:
            total_jours = (s.date_expiration - s.date_souscription).days
            jours_ecoules = (date.today() - s.date_souscription).days
            if total_jours > 0:
                pourcentage = int((jours_ecoules / total_jours) * 100)
                if pourcentage > 100:
                    pourcentage = 100
        
        couleur = 'green'
        if jours_restants_assurance <= 15:
            couleur = 'warn'
        
        assurances_actives.append({
            'id': s.id,
            'produit': s.produit.nom if s.produit else 'Assurance',
            'date_debut': s.date_souscription,
            'date_expiration': s.date_expiration,
            'expire_bientot': jours_restants_assurance <= 15,
            'jours_restants': jours_restants_assurance,
            'pourcentage': pourcentage,
            'couleur': couleur
        })
    
    context = {
        'credit_actif': int(credit_actif_montant_total) if credit_actif_montant_total > 0 else 0,
        'pourcentage_rembourse': pourcentage_rembourse_total,
        'total_rembourse': int(total_rembourse_total),
        'reste_a_payer': int(reste_a_payer_total),
        'mensualite': int(mensualite_total),
        'duree_credit': duree_credit_total,
        'prochaine_echeance_date': prochaine_echeance_date,
        'jours_restants': jours_restants,
        'dernieres_transactions': dernieres_transactions,
        'assurances_actives': assurances_actives,
        'demandes_client': demandes_client,
    }
    
    return render(request, 'dashboard_client.html', context)


# ==================== DASHBOARD AGENT ====================

@login_required
def dashboard_agent(request):
    """Tableau de bord pour les agents (version simplifiee)"""
    
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    demandes_attente = DemandeMicrocredit.objects.filter(statut='soumise').order_by('-date_soumission')
    demandes_analyse = DemandeMicrocredit.objects.filter(statut='en_analyse').order_by('-date_soumission')
    demandes_approuvees = DemandeMicrocredit.objects.filter(statut='approuvee').order_by('-date_mise_a_jour')
    
    echeances_impayees = Echeance.objects.filter(
        statut='en_attente'
    ).select_related('demande__client').order_by('date_echeance')
    
    total_du = sum(float(e.montant_du) for e in echeances_impayees)
    echeances_payees_mois = Echeance.objects.filter(
        statut='payee',
        date_paiement__gte=date.today().replace(day=1)
    )
    total_paye_mois = sum(float(e.montant_du) for e in echeances_payees_mois)
    
    taux_recouvrement = 0
    if total_du + total_paye_mois > 0:
        taux_recouvrement = round((total_paye_mois / (total_paye_mois + total_du)) * 100)
    
    assurances_actives = Souscription.objects.filter(statut='active').count()
    
    conversations = Conversation.objects.filter(
        statut='active'
    ).order_by('-updated_at')[:10]
    
    conversations_data = []
    for conv in conversations:
        dernier_message = Message.objects.filter(conversation=conv).order_by('-created_at').first()
        messages_non_lus = Message.objects.filter(
            conversation=conv,
            est_lu=False
        ).exclude(expediteur=request.user).count()
        
        conversations_data.append({
            'id': conv.id,
            'client_name': conv.client.get_full_name() or conv.client.username,
            'client_initials': (conv.client.first_name[0] if conv.client.first_name else conv.client.username[0]) + 
                              (conv.client.last_name[0] if conv.client.last_name else ''),
            'last_message': dernier_message.contenu[:50] if dernier_message else 'Aucun message',
            'last_message_time': dernier_message.created_at if dernier_message else conv.updated_at,
            'unread_count': messages_non_lus
        })
    
    context = {
        'demandes_attente': demandes_attente,
        'demandes_attente_count': demandes_attente.count(),
        'demandes_analyse': demandes_analyse,
        'demandes_approuvees': demandes_approuvees,
        'echeances_impayees': echeances_impayees,
        'taux_recouvrement': taux_recouvrement,
        'assurances_actives': assurances_actives,
        'chats_actifs': len(conversations_data),
        'conversations': conversations_data,
    }
    
    return render(request, 'dashboard_agent.html', context)


# ==================== DASHBOARD ADMIN ====================

@login_required
@user_passes_test(is_admin)
def dashboard_admin(request):
    """Tableau de bord pour les administrateurs"""
    
    agents = User.objects.filter(role='agent')
    
    total_clients = User.objects.filter(role='client').count()
    demandes_en_cours = DemandeMicrocredit.objects.filter(
        statut__in=['soumise', 'en_analyse']
    ).count()
    
    total_du = Echeance.objects.filter(statut='en_attente').aggregate(total=models.Sum('montant_du'))['total'] or 0
    total_paye = Echeance.objects.filter(statut='payee').aggregate(total=models.Sum('montant_du'))['total'] or 0
    total_global = total_du + total_paye
    taux_recouvrement_global = round((total_paye / total_global) * 100) if total_global > 0 else 0
    
    assurances_actives = Souscription.objects.filter(statut='active').count()
    assurances_expirant = Souscription.objects.filter(
        statut='active',
        date_expiration__lte=date.today()
    ).count()
    
    demandes_recentes = DemandeMicrocredit.objects.all().order_by('-date_soumission')[:10]
    
    agents_performance = []
    for agent in agents:
        demandes_traitees = DemandeMicrocredit.objects.filter(agent=agent).count()
        demandes_approuvees = DemandeMicrocredit.objects.filter(agent=agent, statut='approuvee').count()
        score = round((demandes_approuvees / max(demandes_traitees, 1)) * 100)
        
        agents_performance.append({
            'id': agent.id,
            'first_name': agent.first_name,
            'last_name': agent.last_name,
            'demandes_traitees': demandes_traitees,
            'score': score
        })
    
    context = {
        'agents': agents,
        'agents_performance': agents_performance,
        'total_clients': total_clients,
        'demandes_en_cours': demandes_en_cours,
        'taux_recouvrement_global': taux_recouvrement_global,
        'assurances_actives': assurances_actives,
        'assurances_expirant': assurances_expirant,
        'demandes_recentes': demandes_recentes,
    }
    
    return render(request, 'dashboard_admin.html', context)


# ==================== VUES POUR L'ESPACE AGENT ====================

@login_required
def agent_dashboard(request):
    """Tableau de bord principal de l'agent"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    demandes_attente_count = DemandeMicrocredit.objects.filter(statut='soumise').count()
    echeances_impayees_count = Echeance.objects.filter(statut='en_attente', date_echeance__lt=date.today()).count()
    messages_non_lus = Message.objects.filter(est_lu=False).exclude(expediteur=request.user).count()
    
    total_du = Echeance.objects.filter(statut='en_attente').aggregate(total=models.Sum('montant_du'))['total'] or 0
    total_paye = Echeance.objects.filter(statut='payee').aggregate(total=models.Sum('montant_du'))['total'] or 0
    total_global = total_du + total_paye
    taux_recouvrement = round((total_paye / total_global) * 100) if total_global > 0 else 0
    
    demandes_recentes = DemandeMicrocredit.objects.all().order_by('-date_soumission')[:5]
    
    context = {
        'active_tab': 'dashboard',
        'page_title': 'Tableau de bord',
        'page_subtitle': 'Vue d\'ensemble de votre activite',
        'demandes_attente_count': demandes_attente_count,
        'echeances_impayees_count': echeances_impayees_count,
        'messages_non_lus': messages_non_lus,
        'taux_recouvrement': taux_recouvrement,
        'demandes_recentes': demandes_recentes,
    }
    return render(request, 'dashboard_agent.html', context)


@login_required
def agent_demandes(request):
    """Gestion des demandes de credit"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    context = {
        'active_tab': 'demandes',
        'page_title': 'Demandes de credit',
        'page_subtitle': 'Gerez les demandes des clients',
        'demandes': DemandeMicrocredit.objects.all().order_by('-date_soumission'),
        'demandes_soumises': DemandeMicrocredit.objects.filter(statut='soumise'),
        'demandes_analyse': DemandeMicrocredit.objects.filter(statut='en_analyse'),
        'demandes_approuvees': DemandeMicrocredit.objects.filter(statut='approuvee'),
        'demandes_rejetees': DemandeMicrocredit.objects.filter(statut='rejetee'),
        'demandes_decaissees': DemandeMicrocredit.objects.filter(statut='decaissee'),
        'demandes_attente_count': DemandeMicrocredit.objects.filter(statut='soumise').count(),
    }
    return render(request, 'agent_demandes.html', context)


@login_required
def agent_remboursements(request):
    """Suivi des remboursements"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    echeances = Echeance.objects.select_related('demande__client').order_by('date_echeance')
    
    context = {
        'active_tab': 'remboursements',
        'page_title': 'Remboursements',
        'page_subtitle': 'Suivez les paiements des clients',
        'echeances': echeances,
        'echeances_impayees_count': echeances.filter(statut='en_attente', date_echeance__lt=date.today()).count(),
        'now': date.today(),
    }
    return render(request, 'agent_remboursements.html', context)


@login_required
def agent_assurances(request):
    """Gestion des assurances clients"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    context = {
        'active_tab': 'assurances',
        'page_title': 'Assurances',
        'page_subtitle': 'Suivez les souscriptions des clients',
        'souscriptions': Souscription.objects.select_related('client', 'produit').all(),
        'souscriptions_recentes_count': Souscription.objects.filter(date_souscription__gte=date.today().replace(day=1)).count(),
    }
    return render(request, 'agent_assurances.html', context)


@login_required
def agent_clients(request):
    """Gestion des clients"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    clients = User.objects.filter(role='client')
    regions = clients.exclude(region__isnull=True).exclude(region='').values_list('region', flat=True).distinct()
    
    context = {
        'active_tab': 'clients',
        'page_title': 'Clients',
        'page_subtitle': 'Consultez et gerez les clients',
        'clients': clients,
        'regions': regions,
    }
    return render(request, 'agent_clients.html', context)


@login_required
def client_historique(request, client_id):
    """Historique complet d'un client (crédits, assurances, paiements)"""
    if request.user.role not in ['agent', 'admin']:
        return redirect('dashboard_client')
    
    client = get_object_or_404(User, id=client_id, role='client')
    
    demandes = DemandeMicrocredit.objects.filter(client=client).order_by('-date_soumission')
    souscriptions = Souscription.objects.filter(client=client).order_by('-date_souscription')
    paiements = Echeance.objects.filter(demande__client=client, statut='payee').order_by('-date_paiement')
    
    context = {
        'active_tab': 'clients',
        'page_title': f'Historique - {client.get_full_name()}',
        'page_subtitle': 'Tous les credits, assurances et paiements du client',
        'client': client,
        'demandes': demandes,
        'souscriptions': souscriptions,
        'paiements': paiements,
    }
    return render(request, 'agent_client_historique.html', context)