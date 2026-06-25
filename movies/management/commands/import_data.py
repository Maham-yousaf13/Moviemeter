# movies/management/commands/import_data.py
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from movies.models import Movie, Genre
import requests
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Import movies and genres from TMDB API'
    
    # TMDB Genre mapping
    GENRE_MAP = {
        28: "Action", 12: "Adventure", 16: "Animation",
        35: "Comedy", 80: "Crime", 99: "Documentary",
        18: "Drama", 10751: "Family", 14: "Fantasy",
        36: "History", 27: "Horror", 10402: "Music",
        9648: "Mystery", 10749: "Romance", 878: "Science Fiction",
        10770: "TV Movie", 53: "Thriller", 10752: "War",
        37: "Western"
    }
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--api-key',
            type=str,
            required=True,
            help='TMDB API key (get from https://www.themoviedb.org/settings/api)'
        )
        parser.add_argument(
            '--pages',
            type=int,
            default=10,
            help='Number of pages to import (default: 10)'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before import'
        )
    
    def handle(self, *args, **options):
        api_key = options['api_key']
        pages = options['pages']
        
        self.stdout.write(self.style.SUCCESS('🚀 Starting movie import...'))
        
        # Clear existing data if requested
        if options['clear']:
            self.clear_data()
        
        # Import genres first
        self.import_genres()
        
        # Import movies
        self.import_movies(api_key, pages)
        
        self.stdout.write(self.style.SUCCESS('✅ Import completed successfully!'))
    
    def clear_data(self):
        """Clear existing data"""
        confirm = input('⚠️ This will delete all existing data. Continue? (y/n): ')
        if confirm.lower() == 'y':
            Movie.objects.all().delete()
            Genre.objects.all().delete()
            self.stdout.write('🗑️ Data cleared successfully!')
        else:
            raise CommandError('Import cancelled by user')
    
    def import_genres(self):
        """Import genres from TMDB"""
        self.stdout.write('📂 Importing genres...')
        
        for genre_id, genre_name in self.GENRE_MAP.items():
            genre, created = Genre.objects.get_or_create(
                tmdb_id=genre_id,
                defaults={'name': genre_name}
            )
            if created:
                self.stdout.write(f'  ➕ Added genre: {genre_name}')
        
        self.stdout.write(self.style.SUCCESS(f'✅ Imported {Genre.objects.count()} genres'))
    
    def import_movies(self, api_key, pages):
        """Import movies from TMDB"""
        self.stdout.write(f'🎬 Importing movies from {pages} pages...')
        
        base_url = 'https://api.themoviedb.org/3'
        total_imported = 0
        
        for page in range(1, pages + 1):
            try:
                url = f'{base_url}/movie/popular'
                params = {
                    'api_key': api_key,
                    'page': page,
                    'language': 'en-US'
                }
                
                self.stdout.write(f'  📄 Fetching page {page}/{pages}...')
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                if 'results' not in data:
                    self.stdout.write(self.style.WARNING(f'⚠️ No results in page {page}'))
                    continue
                
                with transaction.atomic():
                    for movie_data in data['results']:
                        try:
                            movie = self.create_or_update_movie(movie_data)
                            total_imported += 1
                        except Exception as e:
                            self.stdout.write(
                                self.style.ERROR(f'❌ Error importing movie: {str(e)}')
                            )
                
                # Rate limiting - be nice to TMDB API
                time.sleep(0.3)
                
            except requests.exceptions.RequestException as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ API request failed: {str(e)}')
                )
                continue
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ Imported {total_imported} movies')
        )
    
    def create_or_update_movie(self, movie_data):
        """Create or update a single movie"""
        # Check if movie exists
        movie, created = Movie.objects.get_or_create(
            tmdb_id=movie_data['id'],
            defaults={
                'title': movie_data.get('title', 'Unknown'),
                'overview': movie_data.get('overview', ''),
                'rating': movie_data.get('vote_average', 0),
                'vote_count': movie_data.get('vote_count', 0),
                'popularity': movie_data.get('popularity', 0),
                'poster_path': movie_data.get('poster_path', ''),
                'backdrop_path': movie_data.get('backdrop_path', ''),
            }
        )
        
        # Update release date
        if movie_data.get('release_date'):
            try:
                movie.release_date = datetime.strptime(
                    movie_data['release_date'],
                    '%Y-%m-%d'
                ).date()
            except ValueError:
                pass
        
        # Add genres
        for genre_id in movie_data.get('genre_ids', []):
            try:
                genre = Genre.objects.get(tmdb_id=genre_id)
                movie.genres.add(genre)
            except Genre.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'⚠️ Genre {genre_id} not found for {movie.title}')
                )
        
        movie.save()
        
        if created:
            self.stdout.write(f'  ➕ Added: {movie.title}')
        else:
            self.stdout.write(f'  🔄 Updated: {movie.title}')
        
        return movie