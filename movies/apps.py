"""
Application configuration for the Movies app.
This file defines the app's configuration class.
"""

from django.apps import AppConfig

class MoviesConfig(AppConfig):
    """
    Configuration for the Movies app.
    This class is referenced in settings.py INSTALLED_APPS.
    """
    
    # Default primary key field type
    default_auto_field = 'django.db.models.BigAutoField'
    
    # Name of the app (must match the folder name)
    name = 'movies'