# delete_adult_movies_final.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviemeter.settings')
django.setup()

from movies.models import Movie

# 🚫 Exact movies jo aap delete karna chahte hain
ADULT_MOVIES = [
    'Sex',
    'Sex Demons: Ghosts Obsessed With Sex',
    'Sexual Compatibility',
    'Scandal Queen',
    'The Other Side of The SEX',
    'Sexmission',
    'Whisper of the Flesh',
    'Mi prima la sexóloga 2 (de la fantasía a la realidad)',
    'Actresses: Sex Audition',
    'Sexy Beast',
]

def delete_specific_movies():
    deleted_count = 0
    
    print("🚀 Starting deletion...")
    print("=" * 50)
    
    for title in ADULT_MOVIES:
        # Exact match
        movies = Movie.objects.filter(title__iexact=title)
        count = movies.count()
        
        if count > 0:
            print(f"🗑️ Deleting: '{title}' ({count} movie)")
            movies.delete()
            deleted_count += count
        else:
            print(f"⏭️ Not found: '{title}'")
    
    print("=" * 50)
    print(f"✅ Deleted: {deleted_count} movies")
    print(f"📊 Remaining movies: {Movie.objects.count()}")

if __name__ == "__main__":
    delete_specific_movies()