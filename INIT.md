# Initialisation de la GMAO

## Étapes d'installation

### 1. Installer les dépendances
```bash
cd backend
pip install -r requirements.txt
```

### 2. Créer les migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Créer un superutilisateur (optionnel)
```bash
python manage.py createsuperuser
```

### 4. Initialiser les données de base
```bash
python manage.py init_data
```

Cette commande crée :
- 3 utilisateurs de test :
  - **Professeur** : jean.dupont@lycee.fr / prof123
  - **Élève** : marie.martin@lycee.fr / eleve123
  - **Magasinier** : pierre.bernard@lycee.fr / mag123
- Quelques pièces de rechange de base

### 5. Démarrer le serveur
```bash
python manage.py runserver
```

Le serveur sera accessible sur http://localhost:8000

## Accès à l'interface d'administration

L'interface d'administration Django est accessible sur :
http://localhost:8000/admin/

## Sécurité

⚠️ **Important** : En production, changez :
- `SECRET_KEY` dans `settings.py`
- Les mots de passe par défaut
- Activez `DEBUG = False`
- Configurez `ALLOWED_HOSTS`

## Base de données

Par défaut, la base de données SQLite est utilisée (`db.sqlite3`).

Pour utiliser PostgreSQL en production :
1. Installez `psycopg2-binary`
2. Modifiez `DATABASES` dans `settings.py`

