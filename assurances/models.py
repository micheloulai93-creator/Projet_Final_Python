from django.db import models
from django.conf import settings
from datetime import date, timedelta


class ProduitAssurance(models.Model):
    TYPE_CHOICES = [
        ('vie', 'Assurance Vie'),
        ('deces_invalidite', 'Décès-Invalidité'),
    ]

    nom = models.CharField(max_length=200)
    type_assurance = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField()
    prime_mensuelle = models.DecimalField(max_digits=10, decimal_places=2)
    capital_garanti = models.DecimalField(max_digits=12, decimal_places=2)
    duree_mois = models.PositiveIntegerField(default=12)
    est_actif = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Nouveau champ image
    image = models.ImageField(
        upload_to='assurances/', 
        blank=True, 
        null=True,
        help_text="Image du produit d'assurance (format recommandé: 400x300px)"
    )
    
    # Champs pour les badges (optionnels)
    est_populaire = models.BooleanField(default=False)
    est_nouveau = models.BooleanField(default=False)
    est_recommande = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Produit d\'assurance'
        verbose_name_plural = 'Produits d\'assurance'

    def __str__(self):
        return f"{self.nom} ({self.get_type_assurance_display()})"
    
    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return '/static/images/assurance-default.jpg'


class Souscription(models.Model):
    STATUT_CHOICES = [
        ('active', 'Active'),
        ('expiree', 'Expirée'),
        ('resiliee', 'Résiliée'),
    ]

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='souscriptions'
    )
    produit = models.ForeignKey(
        ProduitAssurance,
        on_delete=models.PROTECT,
        related_name='souscriptions'
    )
    statut = models.CharField(max_length=15, choices=STATUT_CHOICES, default='active')
    date_souscription = models.DateField(auto_now_add=True)
    date_expiration = models.DateField()
    numero_police = models.CharField(max_length=50, unique=True)
    notification_envoyee = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Souscription'
        verbose_name_plural = 'Souscriptions'
        ordering = ['-date_souscription']

    def __str__(self):
        return f"Police {self.numero_police} - {self.client}"

    def save(self, *args, **kwargs):
        if not self.numero_police:
            import uuid
            self.numero_police = f"POL-{uuid.uuid4().hex[:8].upper()}"
        if not self.date_expiration:
            self.date_expiration = date.today() + timedelta(days=30 * self.produit.duree_mois)
        super().save(*args, **kwargs)

    @property
    def jours_avant_expiration(self):
        return (self.date_expiration - date.today()).days

    @property
    def expire_bientot(self):
        return 0 <= self.jours_avant_expiration <= 15