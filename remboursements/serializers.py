from rest_framework import serializers
from .models import Paiement
from credits.serializers import EcheanceSerializer


class PaiementSerializer(serializers.ModelSerializer):
    echeance_detail = EcheanceSerializer(source='echeance', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)

    class Meta:
        model = Paiement
        fields = '__all__'
        read_only_fields = ['id', 'agent', 'penalite', 'date_paiement']

    def create(self, validated_data):
        validated_data['agent'] = self.context['request'].user
        return super().create(validated_data)