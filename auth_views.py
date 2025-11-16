"""
Vues d'authentification sécurisées
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import make_password
from django.db import transaction
from .models import Utilisateur


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Authentification sécurisée"""
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response(
            {'error': 'Email et mot de passe requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = Utilisateur.objects.get(email=email)
    except Utilisateur.DoesNotExist:
        return Response(
            {'error': 'Identifiants invalides'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    if not user.is_active:
        return Response(
            {'error': 'Compte désactivé'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Vérification du mot de passe
    if not user.check_password(password):
        return Response(
            {'error': 'Identifiants invalides'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    # Créer ou récupérer le token
    token, created = Token.objects.get_or_create(user=user)
    
    return Response({
        'token': token.key,
        'user': {
            'id': user.id,
            'email': user.email,
            'nom': user.last_name,
            'prenom': user.first_name,
            'role': user.role,
            'username': user.username,
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    """Déconnexion - Supprime le token"""
    try:
        request.user.auth_token.delete()
    except:
        pass
    return Response({'message': 'Déconnexion réussie'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    """Récupère les informations de l'utilisateur connecté"""
    user = request.user
    return Response({
        'id': user.id,
        'email': user.email,
        'nom': user.last_name,
        'prenom': user.first_name,
        'role': user.role,
        'username': user.username,
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Inscription (uniquement pour les admins en production)"""
    email = request.data.get('email')
    password = request.data.get('password')
    nom = request.data.get('nom')
    prenom = request.data.get('prenom')
    role = request.data.get('role', 'ELEVE')
    username = request.data.get('username', email)
    
    if not all([email, password, nom, prenom]):
        return Response(
            {'error': 'Tous les champs sont requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if Utilisateur.objects.filter(email=email).exists():
        return Response(
            {'error': 'Cet email est déjà utilisé'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if Utilisateur.objects.filter(username=username).exists():
        return Response(
            {'error': 'Ce nom d\'utilisateur est déjà utilisé'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    with transaction.atomic():
        user = Utilisateur.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=prenom,
            last_name=nom,
            role=role
        )
        token = Token.objects.create(user=user)
    
    return Response({
        'token': token.key,
        'user': {
            'id': user.id,
            'email': user.email,
            'nom': user.last_name,
            'prenom': user.first_name,
            'role': user.role,
            'username': user.username,
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    """Changement de mot de passe"""
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return Response(
            {'error': 'Ancien et nouveau mot de passe requis'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not request.user.check_password(old_password):
        return Response(
            {'error': 'Ancien mot de passe incorrect'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if len(new_password) < 8:
        return Response(
            {'error': 'Le mot de passe doit contenir au moins 8 caractères'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    request.user.set_password(new_password)
    request.user.save()
    
    return Response({'message': 'Mot de passe modifié avec succès'})

