"""
Commande Django pour initialiser les données de base
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from api.models import Utilisateur, Piece


class Command(BaseCommand):
    help = 'Initialise les données de base (utilisateurs, pièces)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Réinitialise les données existantes',
        )

    def handle(self, *args, **options):
        self.stdout.write('=' * 50)
        self.stdout.write(self.style.SUCCESS('Initialisation de la base de données GMAO'))
        self.stdout.write('=' * 50)
        
        # Créer les utilisateurs de base
        users_data = [
            {
                'username': 'jean.dupont',
                'email': 'jean.dupont@lycee.fr',
                'password': 'prof123',
                'first_name': 'Jean',
                'last_name': 'Dupont',
                'role': 'PROFESSEUR'
            },
            {
                'username': 'marie.martin',
                'email': 'marie.martin@lycee.fr',
                'password': 'eleve123',
                'first_name': 'Marie',
                'last_name': 'Martin',
                'role': 'ELEVE'
            },
            {
                'username': 'pierre.bernard',
                'email': 'pierre.bernard@lycee.fr',
                'password': 'mag123',
                'first_name': 'Pierre',
                'last_name': 'Bernard',
                'role': 'MAGASINIER'
            },
        ]
        
        self.stdout.write('\n📝 Création des utilisateurs...')
        for user_data in users_data:
            user, created = Utilisateur.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'role': user_data['role'],
                }
            )
            
            # Mettre à jour le mot de passe si l'utilisateur existe déjà
            if not created and options['reset']:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(
                    self.style.WARNING(f'↻ Mot de passe réinitialisé: {user.email}')
                )
            elif created:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Utilisateur créé: {user.email} ({user.role})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'→ Utilisateur existe déjà: {user.email}')
                )
        
        # Créer les pièces de base
        pieces_data = [
            {
                'ref_fournisseur': 'PIECE-001',
                'nom': 'Vis M6x20',
                'quantite_stock': 150,
                'quantite_seuil_min': 50,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-002',
                'nom': 'Roulement 6205',
                'quantite_stock': 25,
                'quantite_seuil_min': 10,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-003',
                'nom': 'Huile ISO 46',
                'quantite_stock': 8,
                'quantite_seuil_min': 5,
                'unite': 'litre'
            },
            {
                'ref_fournisseur': 'PIECE-004',
                'nom': 'Courroie trapézoïdale A50',
                'quantite_stock': 12,
                'quantite_seuil_min': 5,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-005',
                'nom': 'Joint torique 20x2',
                'quantite_stock': 45,
                'quantite_seuil_min': 15,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-006',
                'nom': 'Filtre à air',
                'quantite_stock': 8,
                'quantite_seuil_min': 3,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-007',
                'nom': 'Ampoule LED 12V',
                'quantite_stock': 30,
                'quantite_seuil_min': 10,
                'unite': 'unité'
            },
            {
                'ref_fournisseur': 'PIECE-008',
                'nom': 'Fusible 10A',
                'quantite_stock': 50,
                'quantite_seuil_min': 20,
                'unite': 'unité'
            },
        ]
        
        self.stdout.write('\n📦 Création des pièces de rechange...')
        created_count = 0
        for piece_data in pieces_data:
            piece, created = Piece.objects.get_or_create(
                ref_fournisseur=piece_data['ref_fournisseur'],
                defaults=piece_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ {piece.nom} ({piece.ref_fournisseur})')
                )
            elif options['reset']:
                # Mettre à jour si reset
                for key, value in piece_data.items():
                    setattr(piece, key, value)
                piece.save()
                self.stdout.write(
                    self.style.WARNING(f'↻ {piece.nom} mis à jour')
                )
        
        if created_count == 0 and not options['reset']:
            self.stdout.write(
                self.style.WARNING('→ Toutes les pièces existent déjà')
            )
        
        # Résumé
        self.stdout.write('\n' + '=' * 50)
        self.stdout.write(self.style.SUCCESS('✓ Initialisation terminée avec succès!'))
        self.stdout.write('=' * 50)
        self.stdout.write(f'\n📊 Résumé:')
        self.stdout.write(f'   - Utilisateurs: {Utilisateur.objects.count()}')
        self.stdout.write(f'   - Pièces: {Piece.objects.count()}')
        self.stdout.write(f'\n🔑 Comptes de test:')
        self.stdout.write(f'   - Professeur: jean.dupont@lycee.fr / prof123')
        self.stdout.write(f'   - Élève: marie.martin@lycee.fr / eleve123')
        self.stdout.write(f'   - Magasinier: pierre.bernard@lycee.fr / mag123')
        self.stdout.write('')

