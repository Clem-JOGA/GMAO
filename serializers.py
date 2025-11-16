"""
Serializers pour l'API GMAO
"""
from rest_framework import serializers
from .models import (
    Utilisateur, Equipement, Piece, TravailPratique,
    NotationTP, OrdreTravail, MouvementStock, Document
)


class UtilisateurSerializer(serializers.ModelSerializer):
    """Serializer pour les utilisateurs"""
    class Meta:
        model = Utilisateur
        fields = ['id', 'email', 'username', 'first_name', 'last_name', 'role']
        read_only_fields = ['id']


class EquipementSerializer(serializers.ModelSerializer):
    """Serializer pour les équipements"""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    criticite_display = serializers.CharField(source='get_criticite_display', read_only=True)
    
    class Meta:
        model = Equipement
        fields = [
            'id', 'reference', 'description', 'statut', 'statut_display',
            'criticite', 'criticite_display', 'localisation_x', 'localisation_y',
            'date_creation', 'date_modification'
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']


class PieceSerializer(serializers.ModelSerializer):
    """Serializer pour les pièces"""
    alerte_stock = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Piece
        fields = [
            'id', 'ref_fournisseur', 'nom', 'quantite_stock',
            'quantite_seuil_min', 'unite', 'alerte_stock',
            'date_creation', 'date_modification'
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']


class TravailPratiqueSerializer(serializers.ModelSerializer):
    """Serializer pour les travaux pratiques"""
    affectations_eleves = UtilisateurSerializer(many=True, read_only=True)
    affectations_eleves_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Utilisateur.objects.filter(role='ELEVE'),
        source='affectations_eleves',
        write_only=True,
        required=False
    )
    affectations_machines = EquipementSerializer(many=True, read_only=True)
    affectations_machines_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Equipement.objects.all(),
        source='affectations_machines',
        write_only=True,
        required=False
    )
    documents = serializers.SerializerMethodField()
    
    class Meta:
        model = TravailPratique
        fields = [
            'id', 'titre', 'description', 'consignes_json', 'bareme_json',
            'date_creation', 'date_modification', 'date_limite',
            'affectations_eleves', 'affectations_eleves_ids',
            'affectations_machines', 'affectations_machines_ids',
            'documents'
        ]
        read_only_fields = ['id', 'date_creation', 'date_modification']
    
    def get_documents(self, obj):
        """Récupère les documents associés"""
        documents = obj.documents.all()
        return [{'id': d.id, 'nom': d.nom, 'categorie': d.categorie, 'url': d.fichier.url} for d in documents]


class NotationTPSerializer(serializers.ModelSerializer):
    """Serializer pour les notations de TP"""
    eleve = UtilisateurSerializer(read_only=True)
    tp = TravailPratiqueSerializer(read_only=True)
    
    class Meta:
        model = NotationTP
        fields = [
            'id', 'tp', 'eleve', 'notes_criteres', 'score_final',
            'feedback_general', 'date_notation', 'date_modification'
        ]
        read_only_fields = ['id', 'date_notation', 'date_modification']


class OrdreTravailSerializer(serializers.ModelSerializer):
    """Serializer pour les ordres de travail"""
    equipement = EquipementSerializer(read_only=True)
    equipement_id = serializers.PrimaryKeyRelatedField(
        queryset=Equipement.objects.all(),
        source='equipement',
        write_only=True
    )
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = OrdreTravail
        fields = [
            'id', 'equipement', 'equipement_id', 'type', 'type_display',
            'statut', 'statut_display', 'description', 'date_creation',
            'date_echeance', 'date_fin', 'cree_par'
        ]
        read_only_fields = ['id', 'date_creation', 'cree_par']


class MouvementStockSerializer(serializers.ModelSerializer):
    """Serializer pour les mouvements de stock"""
    piece = PieceSerializer(read_only=True)
    piece_id = serializers.PrimaryKeyRelatedField(
        queryset=Piece.objects.all(),
        source='piece',
        write_only=True
    )
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    utilisateur = UtilisateurSerializer(read_only=True)
    
    class Meta:
        model = MouvementStock
        fields = [
            'id', 'piece', 'piece_id', 'type', 'type_display',
            'quantite', 'motif', 'date', 'utilisateur'
        ]
        read_only_fields = ['id', 'date', 'utilisateur']


class DocumentSerializer(serializers.ModelSerializer):
    """Serializer pour les documents"""
    upload_par = UtilisateurSerializer(read_only=True)
    categorie_display = serializers.CharField(source='get_categorie_display', read_only=True)
    
    class Meta:
        model = Document
        fields = [
            'id', 'nom', 'description', 'categorie', 'categorie_display',
            'fichier', 'date_upload', 'upload_par', 'tp', 'equipement'
        ]
        read_only_fields = ['id', 'date_upload', 'upload_par']
