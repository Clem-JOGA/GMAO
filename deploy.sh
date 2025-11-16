#!/bin/bash
# Script de déploiement pour panel serveur

echo "=== Déploiement GMAO ==="

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "manage.py" ]; then
    echo "Erreur: manage.py non trouvé. Exécutez ce script depuis le dossier backend/"
    exit 1
fi

# Activer l'environnement virtuel si présent
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Installer les dépendances
echo "Installation des dépendances..."
pip install -r requirements.txt

# Créer les migrations
echo "Création des migrations..."
python manage.py makemigrations

# Appliquer les migrations
echo "Application des migrations..."
python manage.py migrate

# Collecter les fichiers statiques
echo "Collecte des fichiers statiques..."
python manage.py collectstatic --noinput

# Initialiser les données (optionnel)
read -p "Voulez-vous initialiser les données de base ? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python manage.py init_data
fi

echo "=== Déploiement terminé ==="
echo "N'oubliez pas de :"
echo "1. Configurer le fichier .env avec vos paramètres"
echo "2. Configurer votre serveur web (Apache/Nginx)"
echo "3. Vérifier les permissions des fichiers"
echo "4. Tester l'application"

