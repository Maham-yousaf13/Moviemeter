"""
ASGI configuration for MovieMeter project.
This is the entry point for ASGI servers (like Daphne, Uvicorn).
"""

import os
from django.core.asgi import get_asgi_application

# Set the default settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviemeter.settings')

# Create the ASGI application
application = get_asgi_application()