from django.db import models
from django.conf import settings
from datetime import date
from decimal import Decimal


class DemandeMicrocredit(models.Model):
    STATUT_CHOICES = [
        ('soumise', 'Soumise'),
        ('en_analyse', 'En analyse'),
        ('approuvee', 'Approuvée'),
        ('rejetee', 'Rejetée'),
        ('decaissee', 'Décaissée'),
        ('remboursee', 'Remboursée'),
    ]

    TYPE_CHOICES = [
        ('hebdomadaire', 'Remboursement hebdomadaire'),
        ('mensuel', 'Remboursement mensuel'),
    ]

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='demandes_credit',
        limit_choices_to={'role': 'client'}
    )
    agent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='dossiers_traites',
        limit_choices_to={'role__in': ['agent', 'admin']}
    )
    montant_demande = models.DecimalField(max_digits=12, decimal_places=2)
    duree_mois = models.PositiveIntegerField(help_text="Durée en mois")
    type_remboursement = models.CharField(max_length=20, choices=TYPE_CHOICES, default='mensuel')
    motif = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='soumise')
    score_eligibilite = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    montant_approuve = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    taux_interet = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('12.00'))
    piece_justificative = models.FileField(upload_to='pieces_justificatives/', blank=True, null=True)
    commentaire_agent = models.TextField(blank=True, null=True)
    date_soumission = models.DateTimeField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    date_decaissement = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = 'Demande de microcrédit'
        verbose_name_plural = 'Demandes de microcrédits'
        ordering = ['-date_soumission']

    def __str__(self):
        return f"Crédit #{self.id} - {self.client} - {self.statut}"

    def calculer_score_eligibilite(self):
        """Calcule un score d'éligibilité de 0 à 100"""
        
        score = 50  # Score de base
        
        # 1. Critère : Montant demandé
        montant = float(self.montant_demande)
        if montant <= 100000:
            score += 15
        elif montant <= 250000:
            score += 10
        elif montant <= 500000:
            score += 5
        else:
            score -= 10
        
        # 2. Critère : Durée
        if self.duree_mois <= 6:
            score += 10
        elif self.duree_mois <= 12:
            score += 5
        else:
            score -= 5
        
        # 3. Critère : Historique du client (ancienneté)
        if self.client.date_joined:
            jours_membre = (date.today() - self.client.date_joined.date()).days
            if jours_membre > 365:
                score += 10
            elif jours_membre > 180:
                score += 5
        
        # 4. Critère : Demandes précédentes (max 3 crédits)
        from .models import DemandeMicrocredit
        demandes_precedentes = DemandeMicrocredit.objects.filter(
            client=self.client,
            statut__in=['decaissee', 'remboursee']
        ).count()
        score += min(demandes_precedentes * 5, 15)
        
        # 5. Critère : Retards antérieurs
        from .models import Echeance
        echeances_retard = Echeance.objects.filter(
            demande__client=self.client,
            statut='en_attente',
            date_echeance__lt=date.today()
        ).count()
        score -= min(echeances_retard * 10, 30)
        
        # 6. Critère : Documents fournis
        if self.piece_justificative:
            score += 5
        
        # 7. Critère : Téléphone renseigné
        if hasattr(self.client, 'telephone') and self.client.telephone:
            score += 5
        
        # Limiter entre 0 et 100
        self.score_eligibilite = max(0, min(100, score))
        return self.score_eligibilite


class Echeance(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('payee', 'Payée'),
        ('retard', 'En retard'),
    ]

    demande = models.ForeignKey(DemandeMicrocredit, on_delete=models.CASCADE, related_name='echeances')
    numero = models.PositiveIntegerField()
    montant_du = models.DecimalField(max_digits=12, decimal_places=2)
    date_echeance = models.DateField()
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='en_attente')
    date_paiement = models.DateField(null=True, blank=True)
    moyen_paiement = models.CharField(max_length=50, blank=True, null=True)
    reference_paiement = models.CharField(max_length=100, blank=True, null=True)
    penalite = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0'))
    montant_total_du = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0'))

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f"Échéance {self.numero} - Crédit #{self.demande.id}"

    def calculer_penalite(self):
        """Calcule la pénalité de retard (2% par jour, max 50%)"""
        if self.statut == 'payee':
            return Decimal('0')
        
        if self.date_echeance < date.today():
            jours_retard = (date.today() - self.date_echeance).days
            penalite = float(self.montant_du) * 0.02 * jours_retard
            penalite = min(penalite, float(self.montant_du) * 0.5)
            return Decimal(str(round(penalite, 2)))
        return Decimal('0')
    
    def verifier_credit_rembourse(self):
        """Vérifie si toutes les échéances du crédit sont payées"""
        from .models import Echeance
        
        echeances = Echeance.objects.filter(demande=self.demande)
        toutes_payees = all(e.statut == 'payee' for e in echeances)
        
        if toutes_payees and self.demande.statut != 'remboursee':
            self.demande.statut = 'remboursee'
            self.demande.save()
            
            # Notification au client
            try:
                from notifications.models import Notification
                Notification.objects.create(
                    destinataire=self.demande.client,
                    type_notification='credit_statut',
                    titre="Crédit remboursé",
                    message=f"Félicitations ! Votre crédit de {self.demande.montant_approuve} FCFA est entièrement remboursé.",
                    est_lu=False,
                    lien=f"/suivi-dossier/{self.demande.id}/"
                )
            except ImportError:
                pass
            print(f"✅ Crédit #{self.demande.id} marqué comme remboursé")
    
    def save(self, *args, **kwargs):
        # Convertir les valeurs en Decimal pour éviter les erreurs de type
        self.penalite = self.calculer_penalite()
        self.montant_total_du = self.montant_du + self.penalite
        super().save(*args, **kwargs)
        
        # Vérifier si le crédit est complètement remboursé
        self.verifier_credit_rembourse()