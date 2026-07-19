import csv
from django.core.management.base import BaseCommand
from django.conf import settings
from movies.models import Movie
from movies.recommendation import invalidate_cache


class Command(BaseCommand):
    help = 'Load movies from dataset/movies.csv into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path', type=str, default=None,
            help='Optional custom path to the CSV file'
        )
        parser.add_argument(
            '--flush', action='store_true',
            help='Delete all existing movies before loading'
        )

    def handle(self, *args, **options):
        path = options['path'] or settings.MOVIES_DATASET_PATH

        if options['flush']:
            deleted, _ = Movie.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'Deleted {deleted} existing records.'))

        created_count = 0
        updated_count = 0

        with open(path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                movie_id = int(row['movie_id'])
                defaults = {
                    'title': row['title'],
                    'genres': row['genres'],
                    'overview': row.get('overview', ''),
                    'director': row.get('director', ''),
                    'cast': row.get('cast', ''),
                    'keywords': row.get('keywords', ''),
                    'release_year': int(row.get('release_year') or 2020),
                    'runtime': int(row.get('runtime') or 120),
                    'rating': float(row.get('rating') or 0.0),
                    'language': row.get('language', 'English'),
                    'poster_url': row.get('poster_url', ''),
                }
                obj, created = Movie.objects.update_or_create(movie_id=movie_id, defaults=defaults)
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        invalidate_cache()

        self.stdout.write(self.style.SUCCESS(
            f'Done. Created {created_count} movies, updated {updated_count} movies.'
        ))
