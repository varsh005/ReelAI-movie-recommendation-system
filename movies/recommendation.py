"""
ReelAI Recommendation Engine
-----------------------------
Content-based filtering using TF-IDF vectorization of each movie's
combined text features (genres + overview + director + cast + keywords)
and Cosine Similarity to find the closest matches.

The similarity matrix is built once and cached in memory (a simple
in-process cache) so repeated recommendation requests are fast. Call
`invalidate_cache()` after bulk-loading/changing the Movie table.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from .models import Movie

_cache = {
    'movie_ids': None,
    'tfidf_matrix': None,
    'vectorizer': None,
}


def invalidate_cache():
    _cache['movie_ids'] = None
    _cache['tfidf_matrix'] = None
    _cache['vectorizer'] = None


def _build_matrix():
    movies = list(Movie.objects.all().order_by('id'))
    if not movies:
        _cache['movie_ids'] = []
        _cache['tfidf_matrix'] = None
        return

    corpus = [m.combined_features for m in movies]
    vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(corpus)

    _cache['movie_ids'] = [m.id for m in movies]
    _cache['tfidf_matrix'] = tfidf_matrix
    _cache['vectorizer'] = vectorizer


def _ensure_matrix():
    if _cache['tfidf_matrix'] is None and _cache['movie_ids'] is None:
        _build_matrix()
    elif _cache['movie_ids'] is not None and len(_cache['movie_ids']) != Movie.objects.count():
        _build_matrix()


def get_similar_movies(movie_id, top_n=10):
    """Return a list of (Movie, similarity_score) tuples similar to the given movie id."""
    _ensure_matrix()
    movie_ids = _cache['movie_ids']
    tfidf_matrix = _cache['tfidf_matrix']

    if not movie_ids or tfidf_matrix is None or movie_id not in movie_ids:
        return []

    idx = movie_ids.index(movie_id)
    sim_scores = cosine_similarity(tfidf_matrix[idx], tfidf_matrix).flatten()

    ranked = sorted(
        ((i, score) for i, score in enumerate(sim_scores) if movie_ids[i] != movie_id),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n]

    result_ids = [movie_ids[i] for i, _ in ranked]
    score_map = {movie_ids[i]: float(score) for i, score in ranked}

    movies_by_id = {m.id: m for m in Movie.objects.filter(id__in=result_ids)}
    return [(movies_by_id[mid], score_map[mid]) for mid in result_ids if mid in movies_by_id]


def get_recommendations_for_user(user, top_n=15):
    """
    Personalized recommendations: aggregate similarity scores across every movie
    the user has favorited or watched, then return the top unseen movies.
    """
    from .models import Favorite, WatchHistory

    _ensure_matrix()
    movie_ids = _cache['movie_ids']
    tfidf_matrix = _cache['tfidf_matrix']

    if not movie_ids or tfidf_matrix is None:
        return []

    seed_ids = set(Favorite.objects.filter(user=user).values_list('movie_id', flat=True))
    seed_ids |= set(WatchHistory.objects.filter(user=user).values_list('movie_id', flat=True))

    if not seed_ids:
        return list(Movie.objects.order_by('-rating')[:top_n])

    seed_indices = [movie_ids.index(mid) for mid in seed_ids if mid in movie_ids]
    if not seed_indices:
        return list(Movie.objects.order_by('-rating')[:top_n])

    seed_matrix = tfidf_matrix[seed_indices]
    avg_scores = cosine_similarity(seed_matrix, tfidf_matrix).mean(axis=0)

    ranked = sorted(
        ((i, score) for i, score in enumerate(avg_scores) if movie_ids[i] not in seed_ids),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n]

    result_ids = [movie_ids[i] for i, _ in ranked]
    movies_by_id = {m.id: m for m in Movie.objects.filter(id__in=result_ids)}
    return [movies_by_id[mid] for mid in result_ids if mid in movies_by_id]


def search_movies(query, queryset=None):
    """Simple search across title, genres, cast, director and keywords."""
    from django.db.models import Q

    qs = queryset if queryset is not None else Movie.objects.all()
    if not query:
        return qs

    return qs.filter(
        Q(title__icontains=query) |
        Q(genres__icontains=query) |
        Q(cast__icontains=query) |
        Q(director__icontains=query) |
        Q(keywords__icontains=query)
    ).distinct()
