"""
WSGI config for fucknroses project.
"""

import os
import logging
from django.core.wsgi import get_wsgi_application

logger = logging.getLogger(__name__)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "fucknroses.settings")

application = get_wsgi_application()

# Démarrer les pollers uniquement dans le processus principal de Gunicorn
if os.environ.get("GUNICORN_WORKER_ID") == "0":
    try:
        from main.payment_polling import start_payment_pollers

        start_payment_pollers()
        logger.info("✅ Pollers de paiement démarrés avec succès")
    except Exception as e:
        logger.error(f"❌ Erreur démarrage pollers: {e}")
