# import_movies_no_romance.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviemeter.settings')
django.setup()

from movies.models import Movie, Genre
import requests
import time
from datetime import datetime

def import_movies_no_romance():
    # 🔑 Replace with your actual TMDB API key
    API_KEY = "28d8090e9e56e224ca60fd61a8e960f0"
    
    # Number of pages to fetch (500 pages × 20 movies = 10,000 movies)
    TOTAL_PAGES = 500
    
    # Counters for tracking progress
    IMPORTED = 0      # New movies added
    SKIPPED = 0       # Movies already in database
    ROMANCE_SKIPPED = 0  # Romance movies excluded
    
    # ❌ Romance genre ID to exclude
    ROMANCE_GENRE_ID = 10749
    
    print(f"🚀 Starting import (Romance excluded) at {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)
    
    # Loop through each page
    for page in range(1, TOTAL_PAGES + 1):
        # TMDB API endpoint for popular movies
        url = "https://api.themoviedb.org/3/movie/popular"
        
        # API parameters
        params = {
            'api_key': API_KEY,
            'page': page,
            'language': 'en-US',
            'without_genres': str(ROMANCE_GENRE_ID)  # 👈 Exclude romance genre
        }
        
        try:
            # Make API request
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            # Stop if no results
            if not data.get('results'):
                break
            
            # Process each movie in the page
            for movie_data in data['results']:
                # Double check: Skip if romance genre is present
                if ROMANCE_GENRE_ID in movie_data.get('genre_ids', []):
                    ROMANCE_SKIPPED += 1
                    continue
                
                # Skip if movie already exists in database
                if Movie.objects.filter(tmdb_id=movie_data['id']).exists():
                    SKIPPED += 1
                    continue
                
                # Create new movie entry
                movie = Movie.objects.create(
                    tmdb_id=movie_data['id'],
                    title=movie_data.get('title', 'Unknown'),
                    overview=movie_data.get('overview', ''),
                    release_date=movie_data.get('release_date', None),
                    rating=movie_data.get('vote_average', 0),
                    vote_count=movie_data.get('vote_count', 0),
                    popularity=movie_data.get('popularity', 0),
                    poster_path=movie_data.get('poster_path', ''),
                    backdrop_path=movie_data.get('backdrop_path', ''),
                )
                
                # Add genres to the movie (except romance)
                for genre_id in movie_data.get('genre_ids', []):
                    if genre_id == ROMANCE_GENRE_ID:
                        continue
                    try:
                        genre = Genre.objects.get(tmdb_id=genre_id)
                        movie.genres.add(genre)
                    except Genre.DoesNotExist:
                        pass
                
                IMPORTED += 1
            
            # Display progress
            print(f"📄 Page {page:3}/{TOTAL_PAGES} | Added: {IMPORTED:4} | Romance Skipped: {ROMANCE_SKIPPED:4}")
            
            # Rate limiting - Be nice to TMDB API
            time.sleep(0.3)
            
        except Exception as e:
            print(f"❌ Error on page {page}: {e}")
            print("⏳ Waiting 5 seconds before retry...")
            time.sleep(5)
            continue
    
    # Final summary
    print("=" * 60)
    print(f"✅ Import Complete!")
    print(f"✅ Movies Added: {IMPORTED}")
    print(f"⏭️  Duplicate Movies Skipped: {SKIPPED}")
    print(f"❌ Romance Movies Skipped: {ROMANCE_SKIPPED}")
    print(f"📊 Total Movies in Database: {Movie.objects.count()}")
    print(f"✅ Finished at: {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    import_movies_no_romance()
    