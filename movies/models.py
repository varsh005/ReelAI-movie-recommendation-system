from django.db import models
from django.contrib.auth.models import User


class Movie(models.Model):
    movie_id = models.IntegerField(unique=True, db_index=True)
    title = models.CharField(max_length=255, db_index=True)
    genres = models.CharField(max_length=255, help_text="Pipe-separated, e.g. Action|Sci-Fi")
    overview = models.TextField(blank=True)
    director = models.CharField(max_length=150, blank=True)
    cast = models.CharField(max_length=300, blank=True)
    keywords = models.CharField(max_length=400, blank=True)
    release_year = models.IntegerField(default=2020)
    runtime = models.IntegerField(default=120, help_text="Runtime in minutes")
    rating = models.FloatField(default=0.0, help_text="Average rating out of 10")
    language = models.CharField(max_length=50, default='English')
    poster_url = models.URLField(max_length=500, blank=True)

    class Meta:
        ordering = ['-rating']

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    @property
    def genre_list(self):
        return [g.strip() for g in self.genres.split('|') if g.strip()]

    @property
    def cast_list(self):
        return [c.strip() for c in self.cast.split(',') if c.strip()][:5]

    @property
    def combined_features(self):
        """Text blob used by the TF-IDF recommendation engine."""
        parts = [
            self.genres.replace('|', ' '),
            self.overview or '',
            self.director or '',
            self.cast.replace(',', ' ') or '',
            self.keywords.replace(',', ' ') or '',
        ]
        return ' '.join(parts)


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='favorited_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'movie')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} ♥ {self.movie.title}"


class WatchHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watch_history')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='watched_by')
    watched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-watched_at']
        verbose_name_plural = 'Watch histories'

    def __str__(self):
        return f"{self.user.username} watched {self.movie.title}"


class WatchLater(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watch_later')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='saved_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'movie')
        ordering = ['-added_at']
        verbose_name_plural = 'Watch later items'

    def __str__(self):
        return f"{self.user.username} -> watch later: {self.movie.title}"
