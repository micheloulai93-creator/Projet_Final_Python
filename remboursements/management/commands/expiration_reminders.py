from django.core.management.base import BaseCommand
from datetime import date, timedelta
from assurances.models import Souscription
from notifications.models import Notification


class Command(BaseCommand):
    help = "Envoie les rappels d'expiration d'assurance J-15"
    
    def handle(self, *args, **options):
        today = date.today()
        date_limite = today + timedelta(days=15)
        
        souscriptions_expirant = Souscription.objects.filter(
            statut='active',
            date_expiration__lte=date_limite,
            date_expiration__gt=today
        ).select_related('client', 'produit')
        
        count = 0
        for s in souscriptions_expirant:
            jours_restants = (s.date_expiration - today).days
            
            Notification.objects.create(
                destinataire=s.client,
                type_notification='assurance',
                titre="⚠️ Votre assurance expire bientôt",
                message=f"Votre couverture '{s.produit.nom}' expire dans {jours_restants} jours. Renouvelez pour ne pas perdre votre protection.",
                est_lu=False,
                lien="/mes-assurances/"
            )
            count += 1
            self.stdout.write(f"Rappel expiration envoyé à {s.client.username}")
        
        self.stdout.write(self.style.SUCCESS(
            f"✅ Rappels d'expiration envoyés : {count}"
        ))