"""
Vues API pour la GMAO avec base de données Django
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from django.db import transaction
from django.db.models import Q, Count, Avg, F
from django.utils import timezone
from datetime import timedelta

from .models import (
    Equipement, Piece, TravailPratique, NotationTP,
    OrdreTravail, MouvementStock, Document
)
from .serializers import (
    EquipementSerializer, PieceSerializer, TravailPratiqueSerializer,
    NotationTPSerializer, OrdreTravailSerializer, MouvementStockSerializer,
    DocumentSerializer
)
from .permissions import (
    IsProfesseur, IsProfesseurOrReadOnly, CanManageMachines
)


# ========== ÉQUIPEMENTS ==========
class EquipementViewSet(ModelViewSet):
    """ViewSet pour les équipements"""
    queryset = Equipement.objects.all()
    serializer_class = EquipementSerializer
    permission_classes = [CanManageMachines]
    
    def get_queryset(self):
        queryset = Equipement.objects.all()
        statut = self.request.query_params.get('statut')
        criticite = self.request.query_params.get('criticite')
        search = self.request.query_params.get('search')
        
        if statut:
            queryset = queryset.filter(statut=statut)
        if criticite:
            queryset = queryset.filter(criticite=criticite)
        if search:
            queryset = queryset.filter(
                Q(reference__icontains=search) |
                Q(description__icontains=search)
            )
        return queryset.order_by('reference')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def equipement_history(request, pk):
    """Historique d'un équipement"""
    try:
        equipement = Equipement.objects.get(pk=pk)
    except Equipement.DoesNotExist:
        return Response(
            {'error': 'Équipement non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    ordres = OrdreTravail.objects.filter(equipement=equipement).order_by('-date_creation')
    serializer = OrdreTravailSerializer(ordres, many=True)
    
    return Response({
        'equipement': EquipementSerializer(equipement).data,
        'historique': serializer.data
    })


# ========== PIÈCES ET STOCK ==========
class PieceViewSet(ModelViewSet):
    """ViewSet pour les pièces"""
    queryset = Piece.objects.all()
    serializer_class = PieceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Piece.objects.all()
        alerte = self.request.query_params.get('alerte')
        search = self.request.query_params.get('search')
        
        if alerte == 'true':
            queryset = queryset.filter(quantite_stock__lte=models.F('quantite_seuil_min'))
        if search:
            queryset = queryset.filter(
                Q(nom__icontains=search) |
                Q(ref_fournisseur__icontains=search)
            )
        return queryset.order_by('nom')


class MouvementStockViewSet(ModelViewSet):
    """ViewSet pour les mouvements de stock"""
    queryset = MouvementStock.objects.all()
    serializer_class = MouvementStockSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = MouvementStock.objects.select_related('piece', 'utilisateur')
        piece_id = self.request.query_params.get('piece_id')
        type_mvt = self.request.query_params.get('type')
        
        if piece_id:
            queryset = queryset.filter(piece_id=piece_id)
        if type_mvt:
            queryset = queryset.filter(type=type_mvt)
        
        return queryset.order_by('-date')[:50]
    
    def perform_create(self, serializer):
        serializer.save(utilisateur=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sortie_stock_rapide(request):
    """Sortie rapide de stock"""
    piece_id = request.data.get('piece_id')
    quantite = request.data.get('quantite')
    motif = request.data.get('motif', 'Sortie manuelle')
    
    if not piece_id or not quantite:
        return Response(
            {'error': 'piece_id et quantite requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        piece = Piece.objects.get(pk=piece_id)
    except Piece.DoesNotExist:
        return Response(
            {'error': 'Pièce non trouvée'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if piece.quantite_stock < quantite:
        return Response(
            {'error': 'Stock insuffisant'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    with transaction.atomic():
        mouvement = MouvementStock.objects.create(
            piece=piece,
            type='SORTIE',
            quantite=quantite,
            motif=motif,
            utilisateur=request.user
        )
        # Le stock est mis à jour automatiquement par le modèle
    
    serializer = MouvementStockSerializer(mouvement)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# ========== TRAVAUX PRATIQUES ==========
class TravailPratiqueViewSet(ModelViewSet):
    """ViewSet pour les travaux pratiques"""
    queryset = TravailPratique.objects.prefetch_related(
        'affectations_eleves', 'affectations_machines', 'documents'
    )
    serializer_class = TravailPratiqueSerializer
    permission_classes = [IsProfesseurOrReadOnly]
    
    def get_queryset(self):
        queryset = TravailPratique.objects.prefetch_related(
            'affectations_eleves', 'affectations_machines', 'documents'
        )
        
        # Si c'est un élève, filtrer uniquement ses TP
        if self.request.user.role == 'ELEVE':
            queryset = queryset.filter(affectations_eleves=self.request.user)
        
        return queryset.order_by('-date_creation')
    
    def perform_create(self, serializer):
        serializer.save()


@api_view(['PATCH'])
@permission_classes([IsProfesseur])
def tp_noter(request, pk):
    """Notation d'un TP"""
    try:
        tp = TravailPratique.objects.get(pk=pk)
    except TravailPratique.DoesNotExist:
        return Response(
            {'error': 'TP non trouvé'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    eleve_id = request.data.get('eleve_id')
    notes_criteres = request.data.get('notes_criteres', {})
    feedback = request.data.get('feedback_general', '')
    
    if not eleve_id:
        return Response(
            {'error': 'eleve_id requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        eleve = tp.affectations_eleves.get(pk=eleve_id)
    except:
        return Response(
            {'error': 'Élève non assigné à ce TP'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Calcul du score
    bareme = tp.bareme_json or []
    score_total = 0.0
    total_poids = sum(c.get('poids', 0) for c in bareme)
    
    if total_poids == 0:
        return Response(
            {'error': 'Barème non défini'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    for critere in bareme:
        critere_id = critere.get('id')
        note_obtenue = notes_criteres.get(str(critere_id), 0)
        note_max = critere.get('note_max', 20)
        poids = critere.get('poids', 0)
        
        score_critere = (note_obtenue / note_max) * poids
        score_total += score_critere
    
    # Créer ou mettre à jour la notation
    notation, created = NotationTP.objects.update_or_create(
        tp=tp,
        eleve=eleve,
        defaults={
            'notes_criteres': notes_criteres,
            'score_final': round(score_total, 2),
            'feedback_general': feedback,
            'note_par': request.user
        }
    )
    
    serializer = NotationTPSerializer(notation)
    return Response(serializer.data)


# ========== ORDRES DE TRAVAIL ==========
class OrdreTravailViewSet(ModelViewSet):
    """ViewSet pour les ordres de travail"""
    queryset = OrdreTravail.objects.select_related('equipement', 'cree_par')
    serializer_class = OrdreTravailSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(cree_par=self.request.user)


# ========== DOCUMENTS ==========
class DocumentViewSet(ModelViewSet):
    """ViewSet pour les documents"""
    queryset = Document.objects.select_related('upload_par', 'tp', 'equipement')
    serializer_class = DocumentSerializer
    permission_classes = [IsProfesseurOrReadOnly]
    
    def get_queryset(self):
        queryset = Document.objects.select_related('upload_par', 'tp', 'equipement')
        categorie = self.request.query_params.get('categorie')
        search = self.request.query_params.get('search')
        
        if categorie:
            queryset = queryset.filter(categorie=categorie)
        if search:
            queryset = queryset.filter(
                Q(nom__icontains=search) |
                Q(description__icontains=search)
            )
        return queryset.order_by('-date_upload')
    
    def perform_create(self, serializer):
        serializer.save(upload_par=self.request.user)


# ========== PLAN INTERACTIF ==========
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def plan_interactif_data(request):
    """Données pour le plan interactif"""
    equipements = Equipement.objects.all()
    equipements_data = []
    
    for eq in equipements:
        equipements_data.append({
            'id': eq.id,
            'reference': eq.reference,
            'statut': eq.statut,
            'criticite': eq.criticite,
            'localisation': {'x': eq.localisation_x, 'y': eq.localisation_y}
        })
    
    return Response({'equipements': equipements_data})


# ========== STATISTIQUES ==========
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Statistiques pour le dashboard"""
    user = request.user
    
    if user.role == 'PROFESSEUR':
        stats = {
            'equipements': Equipement.objects.count(),
            'enService': Equipement.objects.filter(statut='EN_SERVICE').count(),
            'enMaintenance': Equipement.objects.filter(statut='EN_MAINTENANCE').count(),
            'pieces': Piece.objects.count(),
            'alertesStock': Piece.objects.filter(quantite_stock__lte=F('quantite_seuil_min')).count(),
            'tps': TravailPratique.objects.count(),
            'tpsANoter': TravailPratique.objects.filter(
                notations__isnull=True
            ).distinct().count(),
            'otEnAttente': OrdreTravail.objects.filter(statut='PLANIFIE').count(),
            'mttr': 0,  # À calculer depuis les OT terminés
        }
    elif user.role == 'ELEVE':
        tps_assignes = TravailPratique.objects.filter(affectations_eleves=user)
        stats = {
            'tpsEnCours': tps_assignes.count(),
            'tpsTermines': NotationTP.objects.filter(eleve=user).count(),
            'progressionMoyenne': 0,  # À calculer
            'machinesUtilisees': Equipement.objects.filter(
                tps_assignes__affectations_eleves=user
            ).distinct().count(),
        }
    else:  # MAGASINIER
        stats = {
            'totalPieces': Piece.objects.count(),
            'alertesStock': Piece.objects.filter(
                quantite_stock__lte=F('quantite_seuil_min')
            ).count(),
            'stockNormal': Piece.objects.filter(
                quantite_stock__gt=F('quantite_seuil_min')
            ).count(),
            'mouvementsAujourdhui': MouvementStock.objects.filter(
                date__date=timezone.now().date()
            ).count(),
        }
    
    return Response(stats)
