from datetime import time, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from habits.helpers import check_badges, ensure_badges
from habits.models import Habit, HabitLog

HABITS = [
    ('Morning workout', 50, time(6, 0)),
    ('Study 2 hours', 40, time(20, 0)),
    ('English practice', 30, time(21, 0)),
    ('Evening walk', 20, time(18, 30)),
    ('Drink water', 10, time(9, 0)),
]

FRIENDS = [
    ('indrajeet', 3400, 9), ('priya', 2600, 7), ('aman', 1900, 5),
    ('rohit', 1200, 3), ('anjali', 750, 2),
]


class Command(BaseCommand):
    help = 'Create demo users, habits, logs and badges.'

    def handle(self, *args, **options):
        ensure_badges()
        today = timezone.localdate()
        user, _ = User.objects.get_or_create(username='gautam', defaults={'email': 'gautam@example.com'})
        user.set_password('demo12345')
        user.save()
        Profile.objects.update_or_create(user=user, defaults={'total_xp': 2900, 'streak_freezes': 1, 'reminder_enabled': True})

        habits = []
        for name, xp, reminder in HABITS:
            habit, _ = Habit.objects.update_or_create(user=user, name=name, defaults={'xp_value': xp, 'reminder_time': reminder, 'is_active': True})
            habits.append(habit)

        # One old day, a gap, then 12 straight days ending yesterday.
        # Today is left open so the first tick extends the streak.
        active_offsets = [14] + list(range(12, 0, -1))
        for offset in active_offsets:
            day = today - timedelta(days=offset)
            for index, habit in enumerate(habits):
                if offset == 14 and index > 1:
                    continue
                if offset % 4 == 0 and index == 4:
                    continue
                HabitLog.objects.update_or_create(habit=habit, date=day, defaults={'xp_earned': habit.xp_value})
        check_badges(user)

        for username, total_xp, streak_days in FRIENDS:
            friend, _ = User.objects.get_or_create(username=username, defaults={'email': f'{username}@example.com'})
            friend.set_password('demo12345')
            friend.save()
            Profile.objects.update_or_create(user=friend, defaults={'total_xp': total_xp})
            habit, _ = Habit.objects.update_or_create(user=friend, name='Daily practice', defaults={'xp_value': 40, 'is_active': True})
            for offset in range(streak_days, 0, -1):
                HabitLog.objects.update_or_create(habit=habit, date=today - timedelta(days=offset), defaults={'xp_earned': 40})
            check_badges(friend)

        self.stdout.write(self.style.SUCCESS('Demo data ready. Login: gautam / demo12345'))
