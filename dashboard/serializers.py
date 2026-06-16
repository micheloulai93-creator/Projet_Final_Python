from rest_framework import serializers
from credits.models import DemandeMicrocredit, Echeance
from accounts.models import User


class AgentDemandeSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='client.get_full_name')
    client_email = serializers.EmailField(source='client.email')
    
    class Meta:
        model = DemandeMicrocredit
        fields = ['id', 'reference', 'client_nom', 'client_email', 'montant_demande',
                  'duree_mois', 'motif', 'statut', 'date_soumission', 'score_eligibilite']


class AgentRemboursementSerializer(serializers.ModelSerializer):
    client_nom = serializers.CharField(source='demande.client.get_full_name')
    client_email = serializers.EmailField(source='demande.client.email')
    credit_id = serializers.IntegerField(source='demande.id')
    
    class Meta:
        model = Echeance
        fields = ['id', 'credit_id', 'client_nom', 'client_email', 'numero',
                  'montant_du', 'date_echeance', 'statut', 'penalite']


class AgentClientSerializer(serializers.ModelSerializer):
    total_credits = serializers.IntegerField(source='demandes_credit.count')
    credits_actifs = serializers.IntegerField()
    
    class Meta:
        model = User
        fields = ['id', 'first_name', 'last_name', 'email', 'telephone', 
                  'region', 'date_joined', 'total_credits', 'credits_actifs']