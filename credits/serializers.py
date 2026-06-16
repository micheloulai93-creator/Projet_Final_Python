from rest_framework import serializers
from .models import DemandeMicrocredit, Echeance


class EcheanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Echeance
        fields = '__all__'
        read_only_fields = ['id']


class DemandeMicrocreditSerializer(serializers.ModelSerializer):
    echeances = EcheanceSerializer(many=True, read_only=True)
    client_nom = serializers.CharField(source='client.get_full_name', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)

    class Meta:
        model = DemandeMicrocredit
        fields = '__all__'
        read_only_fields = ['id', 'client', 'score_eligibilite',
                            'date_soumission', 'date_mise_a_jour']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        demande = super().create(validated_data)
        demande.calculer_score()
        demande.save()
        return demande


class ChangerStatutSerializer(serializers.ModelSerializer):
    class Meta:
        model = DemandeMicrocredit
        fields = ['statut', 'montant_approuve', 'commentaire_agent',
                  'taux_interet', 'date_decaissement']