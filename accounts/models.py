from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    '''Game profile linked to a user. XP and settings live here.'''
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    total_xp = models.PositiveIntegerField(default=0)
    streak_freezes = models.PositiveIntegerField(default=1)
    reminder_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} ({self.total_xp} XP)'
