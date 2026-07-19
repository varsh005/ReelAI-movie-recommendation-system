from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('search/', views.search_view, name='search'),
    path('movie/<int:movie_id>/', views.details_view, name='details'),
    path('recommendations/', views.recommendations_view, name='recommendations'),
    path('favorites/', views.favorites_view, name='favorites'),
    path('history/', views.history_view, name='history'),
    path('history/clear/', views.clear_history, name='clear_history'),
    path('watch-later/', views.watch_later_view, name='watch_later'),
    path('movie/<int:movie_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('movie/<int:movie_id>/watch-later/', views.toggle_watch_later, name='toggle_watch_later'),
]
