from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_CHOICES = [
        ('credit_statut', 'Changement statut crédit'),
        ('paiement', 'Paiement enregistré'),
        ('assurance', 'Assurance souscrite'),
        ('expiration', 'Expiration assurance'),
        ('echeance', 'Alerte échéance'),
        ('info', 'Information générale'),
    ]

    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    type_notification = models.CharField(max_length=20, choices=TYPE_CHOICES)
    titre = models.CharField(max_length=200)
    message = models.TextField()
    est_lu = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    lien = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.titre} → {self.destinataire}"