from django.urls import path
from . import views

app_name = 'poker'

urlpatterns = [
    path('', views.home, name='home'),

    path('players/', views.player_list, name='player_list'),
    path('players/add/', views.player_add, name='player_add'),
    path('players/<int:pk>/delete/', views.player_delete, name='player_delete'),

    path('sessions/', views.session_list, name='session_list'),
    path('sessions/add/', views.session_add, name='session_add'),
    path('sessions/<int:pk>/', views.session_detail, name='session_detail'),
    path('sessions/<int:pk>/delete/', views.session_delete, name='session_delete'),
    path('sessions/<int:session_pk>/add-players/', views.session_add_players, name='session_add_players'),
    path('stats/', views.stats_overview, name='stats_overview'),
    path('stats/<int:pk>/increment/', views.stats_increment, name='stats_increment'),
    path('stats/<int:pk>/delete/', views.stats_delete, name='stats_delete'),
]
