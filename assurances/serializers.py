from rest_framework import serializers
from .models import ProduitAssurance, Souscription


class ProduitAssuranceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProduitAssurance
        fields = '__all__'
        read_only_fields = ['id', 'created_at']


class SouscriptionSerializer(serializers.ModelSerializer):
    produit_detail = ProduitAssuranceSerializer(source='produit', read_only=True)
    client_nom = serializers.CharField(source='client.get_full_name', read_only=True)
    jours_avant_expiration = serializers.ReadOnlyField()
    expire_bientot = serializers.ReadOnlyField()

    class Meta:
        model = Souscription
        fields = '__all__'
        read_only_fields = ['id', 'client', 'numero_police',
                            'date_souscription', 'notification_envoyee']

    def create(self, validated_data):
        validated_data['client'] = self.context['request'].user
        return super().create(validated_data)