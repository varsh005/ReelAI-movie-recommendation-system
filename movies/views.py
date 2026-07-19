from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Movie, Favorite, WatchHistory, WatchLater
from .recommendation import get_similar_movies, get_recommendations_for_user, search_movies


def home_view(request):
    trending = Movie.objects.order_by('-rating')[:12]

    genres_of_interest = ['Action', 'Comedy', 'Drama', 'Sci-Fi', 'Horror', 'Romance', 'Thriller', 'Animation']
    genre_rows = []
    for genre in genres_of_interest:
        movies = Movie.objects.filter(genres__icontains=genre).order_by('-rating')[:12]
        if movies:
            genre_rows.append({'genre': genre, 'movies': movies})

    recommended = []
    if request.user.is_authenticated:
        recommended = get_recommendations_for_user(request.user, top_n=12)

    hero_movie = trending.first()

    context = {
        'hero_movie': hero_movie,
        'trending': trending,
        'genre_rows': genre_rows,
        'recommended': recommended,
    }
    return render(request, 'movies/home.html', context)


def search_view(request):
    query = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '').strip()
    sort = request.GET.get('sort', 'rating')

    results = Movie.objects.all()
    if query:
        results = search_movies(query, results)
    if genre:
        results = results.filter(genres__icontains=genre)

    if sort == 'year':
        results = results.order_by('-release_year')
    elif sort == 'title':
        results = results.order_by('title')
    else:
        results = results.order_by('-rating')

    paginator = Paginator(results, 18)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    all_genres = sorted({g for m in Movie.objects.all() for g in m.genre_list})

    context = {
        'query': query,
        'selected_genre': genre,
        'sort': sort,
        'page_obj': page_obj,
        'all_genres': all_genres,
        'result_count': results.count(),
    }
    return render(request, 'movies/search.html', context)


def details_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    similar = get_similar_movies(movie.id, top_n=8)

    is_favorite = False
    is_watch_later = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, movie=movie).exists()
        is_watch_later = WatchLater.objects.filter(user=request.user, movie=movie).exists()
        WatchHistory.objects.create(user=request.user, movie=movie)

    context = {
        'movie': movie,
        'similar_movies': [m for m, score in similar],
        'is_favorite': is_favorite,
        'is_watch_later': is_watch_later,
    }
    return render(request, 'movies/details.html', context)


@login_required
def recommendations_view(request):
    recommended = get_recommendations_for_user(request.user, top_n=24)
    has_history = Favorite.objects.filter(user=request.user).exists() or \
        WatchHistory.objects.filter(user=request.user).exists()
    context = {
        'recommended': recommended,
        'has_history': has_history,
    }
    return render(request, 'movies/recommendations.html', context)


@login_required
def favorites_view(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('movie')
    context = {'favorites': favorites}
    return render(request, 'movies/favorites.html', context)


@login_required
def history_view(request):
    history = WatchHistory.objects.filter(user=request.user).select_related('movie')[:50]
    context = {'history': history}
    return render(request, 'movies/history.html', context)


@login_required
def watch_later_view(request):
    items = WatchLater.objects.filter(user=request.user).select_related('movie')
    context = {'items': items}
    return render(request, 'movies/watch_later.html', context)


@login_required
def toggle_favorite(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, movie=movie)
    if not created:
        favorite.delete()
        messages.info(request, f'Removed "{movie.title}" from your favorites.')
    else:
        messages.success(request, f'Added "{movie.title}" to your favorites.')
    next_url = request.POST.get('next') or request.GET.get('next') or 'movies:details'
    if next_url == 'movies:details':
        return redirect('movies:details', movie_id=movie.id)
    return redirect(next_url)


@login_required
def toggle_watch_later(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    item, created = WatchLater.objects.get_or_create(user=request.user, movie=movie)
    if not created:
        item.delete()
        messages.info(request, f'Removed "{movie.title}" from Watch Later.')
    else:
        messages.success(request, f'Added "{movie.title}" to Watch Later.')
    next_url = request.POST.get('next') or request.GET.get('next') or 'movies:details'
    if next_url == 'movies:details':
        return redirect('movies:details', movie_id=movie.id)
    return redirect(next_url)


@login_required
def clear_history(request):
    if request.method == 'POST':
        WatchHistory.objects.filter(user=request.user).delete()
        messages.success(request, 'Watch history cleared.')
    return redirect('movies:history')
