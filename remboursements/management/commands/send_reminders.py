from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from credits.models import Echeance
from notifications.models import Notification


class Command(BaseCommand):
    help = 'Envoie les rappels de paiement J-3 et J+1'
    
    def handle(self, *args, **options):
        today = date.today()
        
        # ========== J-3 : Rappel avant échéance ==========
        echeances_j3 = Echeance.objects.filter(
            date_echeance=today + timedelta(days=3),
            statut='en_attente'
        ).select_related('demande__client')
        
        count_j3 = 0
        for e in echeances_j3:
            Notification.objects.create(
                destinataire=e.demande.client,
                type_notification='echeance',
                titre="⏰ Rappel de paiement",
                message=f"Votre échéance du {e.date_echeance.strftime('%d/%m/%Y')} approche. Montant : {int(e.montant_du)} FCFA",
                est_lu=False,
                lien="/historique-paiements/"
            )
            count_j3 += 1
            self.stdout.write(f"Rappel J-3 envoyé à {e.demande.client.username}")
        
        # ========== J+1 : Rappel de retard ==========
        echeances_j1 = Echeance.objects.filter(
            date_echeance=today - timedelta(days=1),
            statut='en_attente'
        ).select_related('demande__client')
        
        count_j1 = 0
        for e in echeances_j1:
            penalite = e.calculer_penalite()
            message = f"⚠️ Votre paiement du {e.date_echeance.strftime('%d/%m/%Y')} est en retard."
            if penalite > 0:
                message += f" Montant dû : {int(e.montant_du)} FCFA + pénalité : {int(penalite)} FCFA"
            
            Notification.objects.create(
                destinataire=e.demande.client,
                type_notification='echeance',
                titre="⚠️ Paiement en retard",
                message=message,
                est_lu=False,
                lien="/historique-paiements/"
            )
            count_j1 += 1
            self.stdout.write(f"Rappel J+1 envoyé à {e.demande.client.username}")
        
        self.stdout.write(self.style.SUCCESS(
            f"✅ Rappels envoyés : {count_j3} J-3, {count_j1} J+1"
        ))