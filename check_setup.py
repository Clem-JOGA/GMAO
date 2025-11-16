#!/usr/bin/env python
"""
Script de vérification de l'installation
"""
import sys

def check_dependencies():
    """Vérifie que toutes les dépendances sont installées"""
    required_packages = [
        'django',
        'rest_framework',
        'corsheaders',
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("❌ Packages manquants:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\nInstallez-les avec: pip install -r requirements.txt")
        return False
    else:
        print("✅ Toutes les dépendances sont installées")
        return True

def check_django():
    """Vérifie que Django peut être importé"""
    try:
        import django
        print(f"✅ Django {django.get_version()} installé")
        return True
    except ImportError:
        print("❌ Django n'est pas installé")
        return False

if __name__ == '__main__':
    print("Vérification de l'installation...\n")
    
    django_ok = check_django()
    deps_ok = check_dependencies()
    
    if django_ok and deps_ok:
        print("\n✅ Configuration correcte! Vous pouvez démarrer le serveur avec:")
        print("   python manage.py runserver")
        sys.exit(0)
    else:
        print("\n❌ Des problèmes ont été détectés. Veuillez les corriger avant de continuer.")
        sys.exit(1)






