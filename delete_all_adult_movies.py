# delete_all_adult_movies.py
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviemeter.settings')
django.setup()

from movies.models import Movie

# 🚫 Extensive adult content keywords (title aur overview dono check honge)
ADULT_KEYWORDS = [
    # Explicit content
    'sex', 'erotic', 'adult', 'xxx', 'sensual',
    'naked', 'strip', 'stripper', 'escort',
    'lust', 'passion', 'seduction', 'intimate',
    'forbidden', 'temptation', 'mistress',
    
    # Suspicious titles (aapki list se)
    'obsessed', 'desire', 'affair',
    'survival skills',  # Isko bhi add kiya
]

def delete_all_adult_movies():
    deleted_count = 0
    total_checked = 0
    deleted_titles = []
    
    all_movies = Movie.objects.all()
    total_movies = all_movies.count()
    
    print(f"🔍 Scanning {total_movies} movies...")
    print("=" * 60)
    
    for movie in all_movies:
        total_checked += 1
        title_lower = movie.title.lower()
        overview_lower = (movie.overview or '').lower()
        
        # Check if any keyword matches
        is_adult = False
        matched_keyword = None
        
        for keyword in ADULT_KEYWORDS:
            if keyword in title_lower or keyword in overview_lower:
                is_adult = True
                matched_keyword = keyword
                break
        
        if is_adult:
            deleted_titles.append(movie.title)
            print(f"🗑️ {movie.title} (matched: '{matched_keyword}')")
            movie.delete()
            deleted_count += 1
        
        # Progress
        if total_checked % 500 == 0:
            print(f"📊 Scanned {total_checked}/{total_movies} movies...")
    
    print("=" * 60)
    print(f"\n✅ Deleted: {deleted_count} movies")
    print(f"📊 Remaining: {Movie.objects.count()} movies")
    
    # Show deleted movies list
    if deleted_titles:
        print("\n📋 Deleted movies:")
        for title in deleted_titles[:20]:  # Pehle 20 dikhayein
            print(f"  - {title}")
        if len(deleted_titles) > 20:
            print(f"  ... and {len(deleted_titles) - 20} more")

if __name__ == "__main__":
    delete_all_adult_movies()