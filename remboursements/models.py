from django.db import models
from django.conf import settings
from credits.models import Echeance


class Paiement(models.Model):
    MODE_CHOICES = [
        ('orange_money', 'Orange Money'),
        ('wave', 'Wave'),
        ('mtn_momo', 'MTN MoMo'),
        ('especes', 'Espèces'),
    ]

    echeance = models.ForeignKey(Echeance, on_delete=models.CASCADE, related_name='paiements')
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='paiements_enregistres'
    )
    montant_paye = models.DecimalField(max_digits=12, decimal_places=2)
    mode_paiement = models.CharField(max_length=20, choices=MODE_CHOICES, default='especes')
    reference_transaction = models.CharField(max_length=100, blank=True, null=True)
    penalite = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_paiement = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = 'Paiement'
        verbose_name_plural = 'Paiements'
        ordering = ['-date_paiement']

    def __str__(self):
        return f"Paiement {self.montant_paye} FCFA - Échéance #{self.echeance.id}"

    def save(self, *args, **kwargs):
        # Calcul pénalité de retard (2% par jour)
        from datetime import date
        if self.echeance.date_echeance < date.today():
            jours_retard = (date.today() - self.echeance.date_echeance).days
            self.penalite = round(float(self.echeance.montant_du) * 0.02 * jours_retard, 2)
        super().save(*args, **kwargs)
        # Mettre à jour le statut de l'échéance
        self.echeance.statut = 'payee'
        self.echeance.date_paiement = date.today()
        self.echeance.save()