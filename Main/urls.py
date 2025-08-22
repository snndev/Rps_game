from django.urls import path
from .views import *

urlpatterns = [
    path("", home, name="home"),
    path("bot/", bot_game, name="bot-game"),
    path("friend/", friend_game, name="friend-game"),
    path('game/join/<uuid:room_code>/', game_room, name='game_room'),
    path('game/create/', create_game, name='create_game'),
]
