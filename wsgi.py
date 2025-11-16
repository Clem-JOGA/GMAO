"""
Configuration WSGI pour la production
"""
import os
from django.core.wsgi import get_wsgi_application

# Utiliser les settings de production si disponible
if os.environ.get('DJANGO_ENV') == 'production':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gmao.settings_prod')
else:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gmao.settings')

application = get_wsgi_application()
