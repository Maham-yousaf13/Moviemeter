# movies/models.py
from django.db import models
from django.urls import reverse

class Genre(models.Model):
    """Movie genre model"""
    tmdb_id = models.IntegerField(unique=True, help_text="TMDB genre ID")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    def get_movie_count(self):
        return self.movies.count()

class Movie(models.Model):
    """Movie model with all details"""
    tmdb_id = models.IntegerField(unique=True, help_text="TMDB movie ID")
    title = models.CharField(max_length=255, db_index=True)
    overview = models.TextField(blank=True, null=True)
    release_date = models.DateField(null=True, blank=True, db_index=True)
    rating = models.FloatField(default=0, db_index=True, help_text="Average rating (0-10)")
    vote_count = models.IntegerField(default=0, help_text="Number of votes")
    popularity = models.FloatField(default=0, db_index=True)
    poster_path = models.CharField(max_length=255, blank=True, null=True)
    backdrop_path = models.CharField(max_length=255, blank=True, null=True)
    genres = models.ManyToManyField(Genre, related_name='movies')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-rating', '-popularity']
        indexes = [
            models.Index(fields=['title']),
            models.Index(fields=['release_date']),
            models.Index(fields=['rating']),
            models.Index(fields=['popularity']),
        ]
    
    def __str__(self):
        year = self.get_year_display()
        return f"{self.title} ({year})"
    
    def get_year(self):
        """Get release year (for templates)"""
        if self.release_date:
            return self.release_date.year
        return None
    
    def get_year_display(self):
        """Get formatted year for display"""
        if self.release_date:
            return str(self.release_date.year)
        return "N/A"
    
    def get_poster_url(self):
        """Get full poster URL with fallback"""
        if self.poster_path:
            # Handle both full URLs and relative paths
            if self.poster_path.startswith('http'):
                return self.poster_path
            return f"https://image.tmdb.org/t/p/w500{self.poster_path}"
        return '/static/images/no-poster.jpg'
    
    def get_poster_thumbnail(self):
        """Get smaller poster for search results"""
        if self.poster_path:
            if self.poster_path.startswith('http'):
                return self.poster_path
            return f"https://image.tmdb.org/t/p/w200{self.poster_path}"
        return '/static/images/no-poster.jpg'
    
    def get_backdrop_url(self):
        """Get full backdrop URL"""
        if self.backdrop_path:
            if self.backdrop_path.startswith('http'):
                return self.backdrop_path
            return f"https://image.tmdb.org/t/p/original{self.backdrop_path}"
        return None
    
    def get_rating_display(self):
        """Get formatted rating with star"""
        if self.rating and self.rating > 0:
            return f"⭐ {self.rating:.1f}/10"
        return "No rating"
    
    def get_absolute_url(self):
        return reverse('movie_detail', kwargs={'movie_id': self.id})

class UserRating(models.Model):
    """User ratings for movies"""
    RATING_CHOICES = [(i, str(i)) for i in range(1, 11)]
    
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='user_ratings')
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='movie_ratings')
    rating = models.IntegerField(choices=RATING_CHOICES)
    review = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['movie', 'user']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.movie.title} ({self.rating}/10)"

class Watchlist(models.Model):
    """User's watchlist"""
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='watchlist')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='in_watchlists')
    added_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'movie']
    
    def __str__(self):
        return f"{self.user.username} - {self.movie.title}"