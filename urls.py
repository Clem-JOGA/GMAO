"""
URLs de l'API GMAO
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, auth_views

router = DefaultRouter()
router.register(r'equipements', views.EquipementViewSet, basename='equipement')
router.register(r'stock/pieces', views.PieceViewSet, basename='piece')
router.register(r'stock/mouvements', views.MouvementStockViewSet, basename='mouvement-stock')
router.register(r'pedagogie/tp', views.TravailPratiqueViewSet, basename='tp')
router.register(r'maintenance/ot', views.OrdreTravailViewSet, basename='ordre-travail')
router.register(r'documents', views.DocumentViewSet, basename='document')

urlpatterns = [
    # Authentification
    path('auth/login/', auth_views.login, name='auth-login'),
    path('auth/logout/', auth_views.logout, name='auth-logout'),
    path('auth/me/', auth_views.me, name='auth-me'),
    path('auth/register/', auth_views.register, name='auth-register'),
    path('auth/change-password/', auth_views.change_password, name='auth-change-password'),
    
    # Routes du router
    path('', include(router.urls)),
    
    # Routes spéciales
    path('equipements/<int:pk>/history/', views.equipement_history, name='equipement-history'),
    path('stock/sortie_rapide/', views.sortie_stock_rapide, name='sortie-stock-rapide'),
    path('pedagogie/tp/<int:pk>/noter/', views.tp_noter, name='tp-noter'),
    path('plan/', views.plan_interactif_data, name='plan-interactif'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard-stats'),
]
