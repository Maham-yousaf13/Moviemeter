# movies/urls.py
from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    # Home and general pages
    path('', views.home, name='home'),
    path('search/', views.search_movies, name='search'),
    path('about/', views.about, name='about'),
    
    # Movie related
    path('movie/<int:movie_id>/', views.movie_detail, name='movie_detail'),
    path('movie/<int:movie_id>/rate/', views.rate_movie, name='rate_movie'),
    
    # Watchlist
    path('watchlist/', views.watchlist_view, name='watchlist'),
    path('watchlist/add/<int:movie_id>/', views.add_to_watchlist, name='add_to_watchlist'),
    path('watchlist/remove/<int:movie_id>/', views.remove_from_watchlist, name='remove_from_watchlist'),
    
    # API endpoints
    path('api/chart-data/', views.chart_data, name='chart_data'),
]