"""
Modèles de données pour la GMAO avec base de données Django
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
import json


class Utilisateur(AbstractUser):
    """Modèle utilisateur personnalisé avec rôles"""
    ROLE_CHOICES = [
        ('PROFESSEUR', 'Professeur'),
        ('ELEVE', 'Élève'),
        ('MAGASINIER', 'Magasinier'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ELEVE')
    email = models.EmailField(unique=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']
    
    class Meta:
        db_table = 'utilisateurs'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.role})"


class Equipement(models.Model):
    """Modèle pour les équipements/machines"""
    STATUT_CHOICES = [
        ('EN_SERVICE', 'En Service'),
        ('EN_MAINTENANCE', 'En Maintenance'),
        ('HORS_SERVICE', 'Hors Service'),
    ]
    
    CRITICITE_CHOICES = [
        (1, 'Faible'),
        (2, 'Moyenne'),
        (3, 'Élevée'),
    ]
    
    reference = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='EN_SERVICE')
    criticite = models.IntegerField(choices=CRITICITE_CHOICES, default=2)
    localisation_x = models.IntegerField(default=0)
    localisation_y = models.IntegerField(default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'equipements'
        verbose_name = 'Équipement'
        verbose_name_plural = 'Équipements'
        ordering = ['reference']
    
    def __str__(self):
        return self.reference


class Piece(models.Model):
    """Modèle pour les pièces de rechange"""
    ref_fournisseur = models.CharField(max_length=100, unique=True)
    nom = models.CharField(max_length=200)
    quantite_stock = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    quantite_seuil_min = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    unite = models.CharField(max_length=20, default='unité')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pieces'
        verbose_name = 'Pièce'
        verbose_name_plural = 'Pièces'
        ordering = ['nom']
    
    def __str__(self):
        return f"{self.nom} ({self.ref_fournisseur})"
    
    @property
    def alerte_stock(self):
        """Retourne True si le stock est en alerte"""
        return self.quantite_stock <= self.quantite_seuil_min


class TravailPratique(models.Model):
    """Modèle pour les travaux pratiques"""
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    consignes_json = models.JSONField(default=list, blank=True)
    bareme_json = models.JSONField(default=list, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    date_limite = models.DateTimeField(blank=True, null=True)
    
    # Relations many-to-many
    affectations_eleves = models.ManyToManyField(
        Utilisateur,
        related_name='tps_assignes',
        blank=True,
        limit_choices_to={'role': 'ELEVE'}
    )
    affectations_machines = models.ManyToManyField(
        Equipement,
        related_name='tps_assignes',
        blank=True
    )
    
    class Meta:
        db_table = 'travaux_pratiques'
        verbose_name = 'Travail Pratique'
        verbose_name_plural = 'Travaux Pratiques'
        ordering = ['-date_creation']
    
    def __str__(self):
        return self.titre


class NotationTP(models.Model):
    """Modèle pour les notations de TP"""
    tp = models.ForeignKey(TravailPratique, on_delete=models.CASCADE, related_name='notations')
    eleve = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='notations')
    notes_criteres = models.JSONField(default=dict)
    score_final = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    feedback_general = models.TextField(blank=True, null=True)
    date_notation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    note_par = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        related_name='notations_donnees',
        limit_choices_to={'role': 'PROFESSEUR'}
    )
    
    class Meta:
        db_table = 'notations_tp'
        verbose_name = 'Notation TP'
        verbose_name_plural = 'Notations TP'
        unique_together = ['tp', 'eleve']
    
    def __str__(self):
        return f"Notation {self.tp.titre} - {self.eleve}"


class OrdreTravail(models.Model):
    """Modèle pour les ordres de travail"""
    TYPE_CHOICES = [
        ('PREVENTIVE', 'Préventive'),
        ('CORRECTIVE', 'Corrective'),
        ('PREDICTIVE', 'Prédictive'),
    ]
    
    STATUT_CHOICES = [
        ('PLANIFIE', 'Planifié'),
        ('EN_COURS', 'En Cours'),
        ('TERMINE', 'Terminé'),
        ('ANNULE', 'Annulé'),
    ]
    
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, related_name='ordres_travail')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PLANIFIE')
    description = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    date_echeance = models.DateTimeField(blank=True, null=True)
    date_fin = models.DateTimeField(blank=True, null=True)
    cree_par = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        related_name='ordres_crees'
    )
    
    class Meta:
        db_table = 'ordres_travail'
        verbose_name = 'Ordre de Travail'
        verbose_name_plural = 'Ordres de Travail'
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"OT #{self.id} - {self.equipement.reference}"


class MouvementStock(models.Model):
    """Modèle pour les mouvements de stock"""
    TYPE_CHOICES = [
        ('ENTREE', 'Entrée'),
        ('SORTIE', 'Sortie'),
    ]
    
    piece = models.ForeignKey(Piece, on_delete=models.CASCADE, related_name='mouvements')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    quantite = models.IntegerField(validators=[MinValueValidator(1)])
    motif = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
    utilisateur = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        related_name='mouvements_stock'
    )
    
    class Meta:
        db_table = 'mouvements_stock'
        verbose_name = 'Mouvement de Stock'
        verbose_name_plural = 'Mouvements de Stock'
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.type} {self.quantite} {self.piece.nom}"
    
    def save(self, *args, **kwargs):
        """Met à jour automatiquement le stock lors de la sauvegarde"""
        super().save(*args, **kwargs)
        if self.type == 'ENTREE':
            self.piece.quantite_stock += self.quantite
        else:  # SORTIE
            self.piece.quantite_stock -= self.quantite
        self.piece.save()


class Document(models.Model):
    """Modèle pour les documents techniques"""
    CATEGORIE_CHOICES = [
        ('TECHNIQUE', 'Document Technique'),
        ('SCHEMA', 'Schéma'),
        ('NOTICE', 'Notice'),
        ('GAMME', 'Gamme'),
        ('AUTRE', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES, default='AUTRE')
    fichier = models.FileField(upload_to='documents/')
    date_upload = models.DateTimeField(auto_now_add=True)
    upload_par = models.ForeignKey(
        Utilisateur,
        on_delete=models.SET_NULL,
        null=True,
        related_name='documents_uploades',
        limit_choices_to={'role': 'PROFESSEUR'}
    )
    
    # Relations optionnelles
    tp = models.ForeignKey(
        TravailPratique,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documents'
    )
    equipement = models.ForeignKey(
        Equipement,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documents'
    )
    
    class Meta:
        db_table = 'documents'
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'
        ordering = ['-date_upload']
    
    def __str__(self):
        return self.nom
