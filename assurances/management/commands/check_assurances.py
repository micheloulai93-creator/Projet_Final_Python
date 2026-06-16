from django.core.management.base import BaseCommand
from datetime import date, timedelta
from assurances.models import Souscription
from notifications.utils import envoyer_notification

class Command(BaseCommand):
    help = "Envoie des rappels pour les assurances qui expirent bientôt"

    def handle(self, *args, **options):
        dans_15_jours = date.today() + timedelta(days=15)
        
        # Cherche les assurances qui expirent dans les 15 jours
        souscriptions = Souscription.objects.filter(
            statut='active',
            date_expiration__lte=dans_15_jours,
            notification_envoyee=False  # Évite d'envoyer 2 fois
        )
        
        # Envoie une notification à chaque client concerné
        for souscription in souscriptions:
            envoyer_notification(
                destinataire=souscription.client,
                type_notif='expiration',
                titre='⚠️ Votre assurance expire bientôt',
                message=f"Votre police {souscription.numero_police} expire le {souscription.date_expiration}",
            )
            souscription.notification_envoyee = True
            souscription.save()
        
        print(f"{souscriptions.count()} notifications envoyées")