"""
Configuration de l'interface d'administration Django
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from api.models import (
    Utilisateur, Equipement, Piece, TravailPratique,
    NotationTP, OrdreTravail, MouvementStock, Document
)


@admin.register(Utilisateur)
class UtilisateurAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Rôle GMAO', {'fields': ('role',)}),
    )


@admin.register(Equipement)
class EquipementAdmin(admin.ModelAdmin):
    list_display = ['reference', 'statut', 'criticite', 'date_creation']
    list_filter = ['statut', 'criticite']
    search_fields = ['reference', 'description']


@admin.register(Piece)
class PieceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'ref_fournisseur', 'quantite_stock', 'quantite_seuil_min', 'alerte_stock']
    list_filter = ['unite']
    search_fields = ['nom', 'ref_fournisseur']


@admin.register(TravailPratique)
class TravailPratiqueAdmin(admin.ModelAdmin):
    list_display = ['titre', 'date_creation', 'date_limite']
    filter_horizontal = ['affectations_eleves', 'affectations_machines']
    search_fields = ['titre', 'description']


@admin.register(NotationTP)
class NotationTPAdmin(admin.ModelAdmin):
    list_display = ['tp', 'eleve', 'score_final', 'date_notation']
    list_filter = ['date_notation']
    search_fields = ['tp__titre', 'eleve__email']


@admin.register(OrdreTravail)
class OrdreTravailAdmin(admin.ModelAdmin):
    list_display = ['id', 'equipement', 'type', 'statut', 'date_creation', 'date_echeance']
    list_filter = ['type', 'statut', 'date_creation']
    search_fields = ['equipement__reference', 'description']


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    list_display = ['piece', 'type', 'quantite', 'date', 'utilisateur']
    list_filter = ['type', 'date']
    search_fields = ['piece__nom', 'motif']


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['nom', 'categorie', 'upload_par', 'date_upload']
    list_filter = ['categorie', 'date_upload']
    search_fields = ['nom', 'description']

