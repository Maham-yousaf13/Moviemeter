"""
WSGI configuration for MovieMeter project.
This is the entry point for WSGI servers (like Gunicorn, uWSGI).
"""

import os
from django.core.wsgi import get_wsgi_application

# Set the default settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviemeter.settings')

# Create the WSGI application
application = get_wsgi_application()