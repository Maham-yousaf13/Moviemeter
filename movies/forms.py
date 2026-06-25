# movies/forms.py
from django import forms
from .models import UserRating

class RatingForm(forms.ModelForm):
    """Form for rating movies"""
    rating = forms.ChoiceField(
        choices=[(i, f"{i} ★") for i in range(1, 11)],
        widget=forms.RadioSelect,
        required=True
    )
    review = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Write your review here...'
        }),
        required=False,
        max_length=500
    )
    
    class Meta:
        model = UserRating
        fields = ['rating', 'review']

class SearchForm(forms.Form):
    """Search form with filters"""
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search movies...',
            'class': 'form-control'
        })
    )
    genre = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    year = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    min_rating = forms.ChoiceField(
        required=False,
        choices=[('', 'Min Rating')] + [(str(i), f'{i}+') for i in range(1, 10)],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    sort = forms.ChoiceField(
        required=False,
        choices=[
            ('rating', 'Top Rated'),
            ('popularity', 'Most Popular'),
            ('newest', 'Newest'),
            ('oldest', 'Oldest'),
            ('title', 'Title'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )