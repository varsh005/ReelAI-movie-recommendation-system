"""
Import real movies (with real poster images) from The Movie Database (TMDB).

Usage:
    python manage.py import_tmdb_movies --pages 5
    python manage.py import_tmdb_movies --pages 5 --source top_rated
    python manage.py import_tmdb_movies --api-key YOUR_KEY --pages 3

Requires a free TMDB API key: https://www.themoviedb.org/settings/api
Set it via --api-key, or as the TMDB_API_KEY environment variable, or in
config/settings.py (TMDB_API_KEY). Each page returns 20 movies.
"""
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from movies.models import Movie
from movies.recommendation import invalidate_cache

TMDB_BASE = "https://api.themoviedb.org/3"
IMG_BASE = "https://image.tmdb.org/t/p/w500"


def _build_session():
    session = requests.Session()
    retry = Retry(
        total=5,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=1, pool_maxsize=1)
    session.mount("https://", adapter)
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (compatible; ReelAI/1.0)",
        "Accept": "application/json",
        "Connection": "close",  # avoid reusing a connection some networks/AV reset
    })
    return session


class Command(BaseCommand):
    help = "Import real movies with real posters from TMDB into the local database."

    def add_arguments(self, parser):
        parser.add_argument('--api-key', type=str, default=None,
                             help='TMDB API key (falls back to TMDB_API_KEY env var / settings)')
        parser.add_argument('--pages', type=int, default=5,
                             help='Number of TMDB result pages to import (20 movies per page)')
        parser.add_argument('--source', type=str, default='popular',
                             choices=['popular', 'top_rated', 'now_playing', 'upcoming'],
                             help='Which TMDB movie list to pull from')
        parser.add_argument('--flush', action='store_true',
                             help='Delete all existing movies before importing')

    def handle(self, *args, **options):
        api_key = options['api_key'] or settings.TMDB_API_KEY
        if not api_key:
            raise CommandError(
                "No TMDB API key found. Pass --api-key YOUR_KEY, or set the "
                "TMDB_API_KEY environment variable. Get a free key at "
                "https://www.themoviedb.org/settings/api"
            )

        if options['flush']:
            deleted, _ = Movie.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Deleted {deleted} existing movies.'))

        self.session = _build_session()
        genre_map = self._fetch_genre_map(api_key)

        created, updated = 0, 0
        for page in range(1, options['pages'] + 1):
            listing = self._get(
                f"{TMDB_BASE}/movie/{options['source']}",
                {"api_key": api_key, "language": "en-US", "page": page},
            )
            if not listing:
                break

            for entry in listing.get('results', []):
                tmdb_id = entry['id']
                details = self._get(
                    f"{TMDB_BASE}/movie/{tmdb_id}",
                    {"api_key": api_key, "append_to_response": "credits"},
                )
                if not details:
                    continue

                director = next(
                    (c['name'] for c in details.get('credits', {}).get('crew', [])
                     if c.get('job') == 'Director'),
                    ''
                )
                cast = ', '.join(
                    c['name'] for c in details.get('credits', {}).get('cast', [])[:5]
                )
                genres = '|'.join(g['name'] for g in details.get('genres', []))
                poster_path = details.get('poster_path')
                poster_url = f"{IMG_BASE}{poster_path}" if poster_path else ''
                release_year = (details.get('release_date') or '2000-01-01')[:4]

                obj, was_created = Movie.objects.update_or_create(
                    movie_id=tmdb_id,
                    defaults={
                        'title': details.get('title', 'Untitled'),
                        'genres': genres or 'Drama',
                        'overview': details.get('overview', ''),
                        'director': director,
                        'cast': cast,
                        'keywords': '',
                        'release_year': int(release_year) if release_year.isdigit() else 2000,
                        'runtime': details.get('runtime') or 120,
                        'rating': round(details.get('vote_average') or 0, 1),
                        'language': (details.get('original_language') or 'en').upper(),
                        'poster_url': poster_url,
                    }
                )
                created += was_created
                updated += (not was_created)

                # Be a good citizen of TMDB's free API rate limits, and give
                # flaky connections room to breathe between requests
                time.sleep(0.15)

            self.stdout.write(f"Page {page} done.")

        invalidate_cache()
        self.stdout.write(self.style.SUCCESS(
            f"Imported from TMDB: {created} created, {updated} updated."
        ))

    def _fetch_genre_map(self, api_key):
        data = self._get(f"{TMDB_BASE}/genre/movie/list", {"api_key": api_key, "language": "en-US"})
        return {g['id']: g['name'] for g in (data or {}).get('genres', [])}

    def _get(self, url, params, retries=3):
        last_error = None
        for attempt in range(1, retries + 1):
            try:
                resp = self.session.get(url, params=params, timeout=20)
                if resp.status_code == 401:
                    raise CommandError("TMDB rejected the API key (401 Unauthorized). Double-check the key.")
                resp.raise_for_status()
                return resp.json()
            except CommandError:
                raise
            except requests.exceptions.RequestException as e:
                last_error = e
                if attempt < retries:
                    time.sleep(1 * attempt)
                    continue
        self.stderr.write(self.style.ERROR(
            f"Network error fetching {url} after {retries} attempts: {last_error}"
        ))
        return None

