from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.views import View
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Count
from django.utils import timezone
from .models import User
from .serializers import RegisterSerializer, UserSerializer, CustomTokenObtainPairSerializer
from credits.models import DemandeMicrocredit


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserListView(generics.ListAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['admin', 'agent']:
            return User.objects.all()
        return User.objects.filter(id=user.id)


class LoginPageView(View):
    template_name = 'login.html'
    
    def get(self, request):
        return render(request, self.template_name)
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Générer JWT token pour les appels API
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            
            # Stocker le token dans la session
            request.session['access_token'] = access_token
            
            # Rediriger selon le rôle
            if user.role == 'admin':
                return redirect('dashboard_admin')
            elif user.role == 'agent':
                return redirect('dashboard_agent')
            else:
                return redirect('dashboard_client')
        
        return render(request, self.template_name, {'error': 'Identifiants incorrects'})


# ==================== API POUR LE DASHBOARD ADMIN ====================

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def liste_agents(request):
    """Liste des agents avec leurs statistiques pour le dashboard admin"""
    
    # Vérifier que l'utilisateur est admin
    if request.user.role not in ['admin']:
        return Response({'error': 'Accès refusé. Droits administrateur requis.'}, status=403)
    
    agents = User.objects.filter(role='agent')
    result = []
    
    for agent in agents:
        # Compter les dossiers traités par l'agent
        nb_dossiers = DemandeMicrocredit.objects.filter(agent=agent).count()
        
        # Compter les dossiers approuvés
        approuves = DemandeMicrocredit.objects.filter(agent=agent, statut='approuvee').count()
        
        # Calculer un score de performance
        if nb_dossiers > 0:
            score = round((approuves / nb_dossiers) * 100)
        else:
            score = 0
        
        # Récupérer la région de l'agent (si le champ existe)
        region = getattr(agent, 'region', 'Abidjan')
        
        result.append({
            'id': agent.id,
            'first_name': agent.first_name,
            'last_name': agent.last_name,
            'email': agent.email,
            'username': agent.username,
            'nb_dossiers': nb_dossiers,
            'score': score,
            'region': region
        })
    
    return Response(result)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def stats_agents(request):
    """Statistiques globales des agents"""
    
    if request.user.role not in ['admin']:
        return Response({'error': 'Accès refusé'}, status=403)
    
    total_agents = User.objects.filter(role='agent').count()
    agents_actifs = User.objects.filter(role='agent', is_active=True).count()
    
    # Nombre total de dossiers traités par tous les agents
    total_dossiers = DemandeMicrocredit.objects.filter(agent__isnull=False).count()
    
    # Nombre de dossiers approuvés
    total_approuves = DemandeMicrocredit.objects.filter(
        agent__isnull=False, 
        statut='approuvee'
    ).count()
    
    taux_success = 0
    if total_dossiers > 0:
        taux_success = round((total_approuves / total_dossiers) * 100)
    
    return Response({
        'total_agents': total_agents,
        'agents_actifs': agents_actifs,
        'total_dossiers_traites': total_dossiers,
        'total_dossiers_approuves': total_approuves,
        'taux_success': taux_success
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def profil_utilisateur(request):
    """Récupérer le profil de l'utilisateur connecté"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mise_a_jour_profil(request):
    """Mettre à jour le profil de l'utilisateur connecté"""
    user = request.user
    data = request.data
    
    # Mettre à jour les champs autorisés
    if 'first_name' in data:
        user.first_name = data['first_name']
    if 'last_name' in data:
        user.last_name = data['last_name']
    if 'email' in data:
        user.email = data['email']
    if 'telephone' in data:
        user.telephone = data['telephone']
    if 'region' in data:
        user.region = data['region']
    if 'date_naissance' in data and data['date_naissance']:
        from datetime import datetime
        user.date_naissance = datetime.strptime(data['date_naissance'], '%Y-%m-%d').date()
    
    user.save()
    
    serializer = UserSerializer(user)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_online_status(request):
    """Met à jour le statut en ligne de l'utilisateur"""
    
    # Vérification supplémentaire de l'authentification
    if not request.user.is_authenticated:
        return Response({'error': 'Non authentifié'}, status=401)
    
    user = request.user
    is_online = request.data.get('is_online', False)
    
    # CORRECTION : Convertir correctement en booléen
    if isinstance(is_online, str):
        is_online = is_online.lower() == 'true'
    elif isinstance(is_online, int):
        is_online = bool(is_online)
    
    # Vérifier si le champ is_online existe
    if hasattr(user, 'is_online'):
        user.is_online = is_online
    else:
        # Alternative : stocker dans last_login pour tracker l'activité
        if is_online:
            user.last_login = timezone.now()
    
    if is_online:
        user.last_activity = timezone.now()
    
    user.save()
    
    return Response({'status': 'ok', 'is_online': is_online})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def change_password(request):
    """Changer le mot de passe de l'utilisateur"""
    from django.contrib.auth import update_session_auth_hash
    from django.contrib.auth.forms import PasswordChangeForm
    
    user = request.user
    form = PasswordChangeForm(user, request.data)
    
    if form.is_valid():
        form.save()
        update_session_auth_hash(request, user)
        return Response({'status': 'Mot de passe changé avec succès'})
    
    errors = []
    for field, error_list in form.errors.items():
        errors.extend(error_list)
    
    return Response({'error': ' '.join(errors)}, status=400)