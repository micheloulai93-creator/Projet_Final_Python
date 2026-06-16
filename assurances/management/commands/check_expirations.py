from django.core.management.base import BaseCommand
from assurances.views import verifier_assurances_expiration

class Command(BaseCommand):
    help = 'Vérifie les assurances qui expirent bientôt et envoie des notifications'

    def handle(self, *args, **options):
        count = verifier_assurances_expiration()
        self.stdout.write(self.style.SUCCESS(f'✅ {count} notifications d\'expiration envoyées'))