#!/usr/bin/env bash
# Render build script — runs automatically on every deploy.
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput
python manage.py migrate

# Seed the movie catalog only if the table is empty (safe on redeploys)
python manage.py shell -c "
from movies.models import Movie
from django.core.management import call_command
if Movie.objects.count() == 0:
    call_command('load_movies')
"
