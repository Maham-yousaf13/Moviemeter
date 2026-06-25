# movies/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import Count, Avg, Q, F
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import Movie, Genre, UserRating, Watchlist
from .forms import RatingForm
import json
from datetime import datetime


def home(request):
    """
    Homepage with featured movies and statistics
    Displays top rated, most popular, and recent releases
    """
    # Get cached statistics or compute new ones
    stats = cache.get('home_stats')
    if not stats:
        stats = {
            'total_movies': Movie.objects.count(),
            'total_genres': Genre.objects.count(),
            'avg_rating': Movie.objects.aggregate(Avg('rating'))['rating__avg'] or 0,
        }
        cache.set('home_stats', stats, 3600)  # Cache for 1 hour
    
    # Fetch movies for different sections
    top_rated = Movie.objects.select_related().order_by('-rating')[:10]
    most_popular = Movie.objects.select_related().order_by('-popularity')[:10]
    recent_releases = Movie.objects.select_related().order_by('-release_date')[:10]
    
    # Get top 6 genres by movie count
    top_genres = Genre.objects.annotate(
        movie_count=Count('movies')
    ).order_by('-movie_count')[:6]
    
    context = {
        'stats': stats,
        'top_rated': top_rated,
        'most_popular': most_popular,
        'recent_releases': recent_releases,
        'top_genres': top_genres,
    }
    return render(request, 'movies/index.html', context)


@cache_page(60 * 15)  # Cache for 15 minutes
def chart_data(request):
    """
    API endpoint that provides all chart data
    Used by Chart.js for rendering analytics dashboard
    """
    cache_key = 'chart_data_v2'
    data = cache.get(cache_key)
    
    if not data:
        try:
            data = {
                'ratings': get_rating_distribution(),
                'yearly': get_yearly_releases(),
                'genres': get_genre_distribution(),
                'scatter': get_popularity_vs_rating(),
                'top_rated': get_top_rated_movies(),
            }
            cache.set(cache_key, data, 60 * 15)  # Cache for 15 minutes
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse(data)


def get_rating_distribution():
    """
    Calculate distribution of movie ratings
    Groups movies by their rating value
    """
    ratings = Movie.objects.values('rating').annotate(
        count=Count('id')
    ).order_by('rating')
    
    return {
        'labels': [f"{r['rating']:.1f}" for r in ratings],
        'values': [r['count'] for r in ratings]
    }


def get_yearly_releases():
    """
    Get count of movies released per year
    Excludes movies with null release dates
    """
    yearly = Movie.objects.exclude(
        release_date__isnull=True
    ).values('release_date__year').annotate(
        count=Count('id')
    ).order_by('release_date__year')
    
    return {
        'labels': [str(y['release_date__year']) for y in yearly],
        'values': [y['count'] for y in yearly]
    }


def get_genre_distribution():
    """
    Get top 10 genres with their movie counts
    Ordered from highest to lowest
    """
    genres = Genre.objects.annotate(
        movie_count=Count('movies')
    ).values('name', 'movie_count').order_by('-movie_count')[:10]
    
    return {
        'labels': [g['name'] for g in genres],
        'values': [g['movie_count'] for g in genres]
    }


def get_popularity_vs_rating():
    """
    Get data for scatter plot - popularity vs rating
    Limited to top 200 movies by popularity
    """
    movies = Movie.objects.values(
        'popularity', 'rating', 'title'
    ).order_by('-popularity')[:200]
    
    return {
        'data': list(movies),
        'label': 'Popularity vs Rating'
    }


def get_top_rated_movies():
    """
    Get top 10 highest rated movies
    Used for charts and quick display
    """
    movies = Movie.objects.values('title', 'rating').order_by('-rating')[:10]
    return {
        'labels': [m['title'][:20] + '...' if len(m['title']) > 20 else m['title'] for m in movies],
        'values': [m['rating'] for m in movies]
    }


def search_movies(request):
    """
    Advanced movie search with multiple filters
    Supports: text search, genre, year, rating filter, sorting, pagination
    """
    # Get query parameters from URL
    query = request.GET.get('q', '').strip()
    genre_id = request.GET.get('genre', '')
    year = request.GET.get('year', '')
    min_rating = request.GET.get('min_rating', '')
    sort_by = request.GET.get('sort', 'rating')
    
    # Start with all movies
    movies = Movie.objects.select_related()
    
    # Apply text search filter
    if query:
        movies = movies.filter(
            Q(title__icontains=query) | 
            Q(overview__icontains=query)
        )
    
    # Apply genre filter
    if genre_id:
        try:
            movies = movies.filter(genres__id=int(genre_id))
        except ValueError:
            pass
    
    # Apply year filter
    if year:
        try:
            movies = movies.filter(release_date__year=int(year))
        except ValueError:
            pass
    
    # Apply minimum rating filter
    if min_rating:
        try:
            movies = movies.filter(rating__gte=float(min_rating))
        except ValueError:
            pass
    
    # Apply sorting
    sort_options = {
        'rating': '-rating',
        'popularity': '-popularity',
        'newest': '-release_date',
        'oldest': 'release_date',
        'title': 'title',
    }
    order_by = sort_options.get(sort_by, '-rating')
    movies = movies.order_by(order_by)
    
    # Pagination - 20 movies per page
    paginator = Paginator(movies, 20)
    page = request.GET.get('page', 1)
    
    try:
        movies_page = paginator.page(page)
    except PageNotAnInteger:
        movies_page = paginator.page(1)
    except EmptyPage:
        movies_page = paginator.page(paginator.num_pages)
    
    # Get filter options for dropdown menus
    genres = Genre.objects.all().order_by('name')
    years = Movie.objects.exclude(
        release_date__isnull=True
    ).dates('release_date', 'year', order='DESC')
    
    context = {
        'movies': movies_page,
        'query': query,
        'genres': genres,
        'years': years,
        'selected_genre': genre_id,
        'selected_year': year,
        'selected_rating': min_rating,
        'selected_sort': sort_by,
        'total_results': paginator.count,
    }
    
    return render(request, 'movies/search_results.html', context)


def movie_detail(request, movie_id):
    """
    Movie detail page showing:
    - Full movie information
    - User ratings and reviews
    - Similar movies based on genres
    """
    # Get movie or return 404
    movie = get_object_or_404(
        Movie.objects.select_related(),
        id=movie_id
    )
    
    # Get current user's rating if logged in
    user_rating = None
    if request.user.is_authenticated:
        user_rating = UserRating.objects.filter(
            movie=movie,
            user=request.user
        ).first()
    
    # Get all ratings with user info (latest 10)
    ratings = UserRating.objects.filter(
        movie=movie
    ).select_related('user').order_by('-created_at')[:10]
    
    # Find similar movies based on shared genres
    similar_movies = Movie.objects.filter(
        genres__in=movie.genres.all()
    ).exclude(
        id=movie.id
    ).distinct().order_by('-rating')[:6]
    
    # Create rating form
    form = RatingForm(instance=user_rating)
    
    context = {
        'movie': movie,
        'user_rating': user_rating,
        'ratings': ratings,
        'similar_movies': similar_movies,
        'form': form,
    }
    
    return render(request, 'movies/movie_detail.html', context)


@login_required
def rate_movie(request, movie_id):
    """
    Handle movie rating submission
    Requires user to be logged in
    Creates or updates user's rating for the movie
    """
    movie = get_object_or_404(Movie, id=movie_id)
    
    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            # Create or update rating
            rating, created = UserRating.objects.update_or_create(
                movie=movie,
                user=request.user,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'review': form.cleaned_data.get('review', '')
                }
            )
            
            # Update movie's average rating
            update_movie_rating(movie)
            
            messages.success(
                request,
                f'Your rating for "{movie.title}" has been saved!'
            )
        else:
            messages.error(request, 'Please check your rating input.')
    
    # ✅ FIXED: Use namespace 'movies:movie_detail'
    return redirect('movies:movie_detail', movie_id=movie_id)


def update_movie_rating(movie):
    """
    Recalculate and update a movie's average rating
    Called after a user submits a rating
    """
    avg_rating = UserRating.objects.filter(
        movie=movie
    ).aggregate(Avg('rating'))['rating__avg']
    
    movie.rating = avg_rating or 0
    movie.vote_count = UserRating.objects.filter(movie=movie).count()
    movie.save()


@login_required
def add_to_watchlist(request, movie_id):
    """
    Add a movie to the logged-in user's watchlist
    Shows appropriate success/info message
    """
    movie = get_object_or_404(Movie, id=movie_id)
    
    watchlist_item, created = Watchlist.objects.get_or_create(
        user=request.user,
        movie=movie
    )
    
    if created:
        messages.success(request, f'"{movie.title}" added to your watchlist!')
    else:
        messages.info(request, f'"{movie.title}" is already in your watchlist.')
    
    # ✅ FIXED: Use namespace 'movies:movie_detail'
    return redirect('movies:movie_detail', movie_id=movie_id)


@login_required
def remove_from_watchlist(request, movie_id):
    """
    Remove a movie from the logged-in user's watchlist
    """
    movie = get_object_or_404(Movie, id=movie_id)
    
    Watchlist.objects.filter(
        user=request.user,
        movie=movie
    ).delete()
    
    messages.success(request, f'"{movie.title}" removed from your watchlist.')
    
    # ✅ FIXED: Use namespace 'movies:movie_detail'
    return redirect('movies:movie_detail', movie_id=movie_id)


def watchlist_view(request):
    """
    Display the logged-in user's watchlist
    Shows all movies saved by the user
    """
    if not request.user.is_authenticated:
        return redirect('admin:login')
    
    watchlist = Watchlist.objects.filter(
        user=request.user
    ).select_related('movie').order_by('-added_at')
    
    context = {
        'watchlist': watchlist,
    }
    return render(request, 'movies/watchlist.html', context)


def about(request):
    """
    About page with information about MovieMeter
    """
    return render(request, 'movies/about.html')