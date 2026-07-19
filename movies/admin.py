from django.contrib import admin
from .models import Movie, Favorite, WatchHistory, WatchLater


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'release_year', 'genres', 'rating', 'language')
    search_fields = ('title', 'genres', 'director', 'cast')
    list_filter = ('language', 'release_year')
    ordering = ('-rating',)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'added_at')
    search_fields = ('user__username', 'movie__title')
    list_filter = ('added_at',)


@admin.register(WatchHistory)
class WatchHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'watched_at')
    search_fields = ('user__username', 'movie__title')
    list_filter = ('watched_at',)


@admin.register(WatchLater)
class WatchLaterAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'added_at')
    search_fields = ('user__username', 'movie__title')
    list_filter = ('added_at',)
