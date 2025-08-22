import uuid
from django.db import models
from django.contrib.auth.models import User

class GameRoom(models.Model):
    room_code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    player1 = models.ForeignKey(User, related_name="player1_games", on_delete=models.CASCADE)
    player2 = models.ForeignKey(User, related_name="player2_games", on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return str(self.room_code)
