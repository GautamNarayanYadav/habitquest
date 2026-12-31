from django.contrib.auth.models import User
from django.db import models

from habits.choices import ALL_DAYS


class Habit(models.Model):
    '''One daily quest, for example Morning workout worth 50 XP.'''
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    name = models.CharField(max_length=120)
    xp_value = models.PositiveIntegerField(default=10)
    days_of_week = models.CharField(max_length=40, default=ALL_DAYS)
    reminder_time = models.TimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-xp_value', 'id']

    def __str__(self):
        return f'{self.name} ({self.xp_value} XP)'


class HabitLog(models.Model):
    '''Proof a habit was done on a day, with the XP it earned.'''
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='logs')
    date = models.DateField()
    xp_earned = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        constraints = [models.UniqueConstraint(fields=['habit', 'date'], name='unique_habit_log_per_day')]

    def __str__(self):
        return f'{self.habit.name} on {self.date}'


class Badge(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=80)
    description = models.CharField(max_length=200)
    icon = models.CharField(max_length=10, default='🏅')

    def __str__(self):
        return self.name


class UserBadge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_badges')
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE, related_name='earned_by')
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'badge'], name='unique_user_badge')]

    def __str__(self):
        return f'{self.user.username} earned {self.badge.name}'
