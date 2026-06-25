# movies/admin.py
from django.contrib import admin
from django.db.models import Count
from .models import Genre, Movie, UserRating, Watchlist

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'tmdb_id', 'get_movie_count']
    search_fields = ['name']
    ordering = ['name']
    
    def get_movie_count(self, obj):
        return obj.movies.count()
    get_movie_count.short_description = 'Movies'

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'rating', 'popularity', 'release_date', 'vote_count']
    list_filter = ['release_date', 'genres']
    search_fields = ['title', 'overview']
    filter_horizontal = ['genres']
    readonly_fields = ['tmdb_id', 'created_at', 'updated_at']
    date_hierarchy = 'release_date'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('genres')

@admin.register(UserRating)
class UserRatingAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'movie__title']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'movie', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user__username', 'movie__title']