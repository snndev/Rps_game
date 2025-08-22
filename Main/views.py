from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from django.contrib.auth.decorators import login_required

def home(request):
    return render(request, "home.html")

def bot_game(request):
    return render(request, "bot_game.html")

def friend_game(request):
    return render(request, "friend_game.html")

@login_required
def create_game(request):
    # yangi xona yaratish
    room = GameRoom.objects.create(player1=request.user)
    return redirect('game_room', room_code=room.room_code)

@login_required
def game_room(request, room_code):
    room = get_object_or_404(GameRoom, room_code=room_code)

    # agar player2 hali yo‘q bo‘lsa va kirgan user boshqa bo‘lsa → qo‘shamiz
    if room.player1 != request.user and room.player2 is None:
        room.player2 = request.user
        room.save()

    return render(request, "game_room.html", {
        "room": room,
        "username": request.user.username
    })
