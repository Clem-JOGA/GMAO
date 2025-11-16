"""
Permissions personnalisées pour la GMAO
"""
from rest_framework import permissions


class IsProfesseur(permissions.BasePermission):
    """Permission pour les professeurs uniquement"""
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'PROFESSEUR'
        )


class IsEleve(permissions.BasePermission):
    """Permission pour les élèves uniquement"""
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'ELEVE'
        )


class IsMagasinier(permissions.BasePermission):
    """Permission pour les magasiniers uniquement"""
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'MAGASINIER'
        )


class IsProfesseurOrReadOnly(permissions.BasePermission):
    """Lecture pour tous, écriture pour les professeurs"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'PROFESSEUR'
        )


class CanManageMachines(permissions.BasePermission):
    """Permission pour gérer les machines (professeurs uniquement)"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'PROFESSEUR'
        )

