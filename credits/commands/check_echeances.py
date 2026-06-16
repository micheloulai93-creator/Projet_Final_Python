from django.core.management.base import BaseCommand
from credits.views import verifier_echeances_imminentes


class Command(BaseCommand):
    help = 'Vérifie les échéances dans 3 jours et notifie les agents'

    def handle(self, *args, **options):
        count = verifier_echeances_imminentes()
        self.stdout.write(
            self.style.SUCCESS(f'✅ {count} notification(s) d\'échéance envoyée(s)')
        )