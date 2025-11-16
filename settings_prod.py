"""
Configuration Django pour la production (hébergement panel serveur)
"""
from .settings import *
import os

# Désactiver le mode debug en production
DEBUG = False

# Domaine de production - À adapter selon votre hébergement
ALLOWED_HOSTS = [
    'votre-domaine.com',
    'www.votre-domaine.com',
    'localhost',
    '127.0.0.1',
]

# Base de données MySQL/PostgreSQL pour la production
# À adapter selon votre configuration d'hébergement
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',  # ou 'postgresql' selon votre serveur
        'NAME': os.environ.get('DB_NAME', 'gmao_db'),
        'USER': os.environ.get('DB_USER', 'gmao_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {
            'charset': 'utf8mb4',
        },
    }
}

# Fichiers statiques et médias
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Sécurité renforcée pour la production
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# CORS - Adapter avec votre domaine frontend
CORS_ALLOWED_ORIGINS = [
    "https://votre-domaine.com",
    "https://www.votre-domaine.com",
]

CORS_ALLOW_CREDENTIALS = True

# Secret key depuis variable d'environnement
SECRET_KEY = os.environ.get('SECRET_KEY', SECRET_KEY)

# Logging en production
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': os.path.join(BASE_DIR, 'logs', 'gmao_prod.log'),
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'ERROR',
    },
}

