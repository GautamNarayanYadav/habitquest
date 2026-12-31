from datetime import timedelta

from django.db.models import Sum
from django.utils import timezone

from accounts.helpers import get_or_create_profile
from habits.choices import BADGE_DEFINITIONS, LEVEL_LADDER
from habits.models import Badge, Habit, HabitLog, UserBadge


def level_for_xp(total_xp):
    '''Return level info for an XP total: level, title and progress.'''
    current = LEVEL_LADDER[0]
    next_level = None
    for entry in LEVEL_LADDER:
        if total_xp >= entry[1]:
            current = entry
        elif next_level is None:
            next_level = entry
    level, floor_xp, title = current
    if next_level is None:
        return {'level': level, 'title': title, 'xp_into_level': total_xp - floor_xp, 'xp_for_next_level': 0, 'xp_to_next_level': 0, 'progress_percent': 100}
    span = next_level[1] - floor_xp
    into = total_xp - floor_xp
    return {'level': level, 'title': title, 'xp_into_level': into, 'xp_for_next_level': span, 'xp_to_next_level': next_level[1] - total_xp, 'progress_percent': round(into * 100 / span) if span else 100}


def active_dates(user):
    return set(HabitLog.objects.filter(habit__user=user).values_list('date', flat=True).distinct())


def current_streak(user, today=None):
    '''Consecutive active days ending today, or yesterday as a grace day.'''
    today = today or timezone.localdate()
    dates = active_dates(user)
    start = today if today in dates else today - timedelta(days=1)
    streak = 0
    day = start
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak


def longest_streak(user):
    dates = sorted(active_dates(user))
    best = run = 0
    previous = None
    for day in dates:
        run = run + 1 if previous and day == previous + timedelta(days=1) else 1
        best = max(best, run)
        previous = day
    return best


def ensure_badges():
    for code, name, description, icon in BADGE_DEFINITIONS:
        Badge.objects.update_or_create(code=code, defaults={'name': name, 'description': description, 'icon': icon})


def award_badge(user, code, earned):
    badge = Badge.objects.filter(code=code).first()
    if badge:
        _, created = UserBadge.objects.get_or_create(user=user, badge=badge)
        if created:
            earned.append({'code': badge.code, 'name': badge.name, 'description': badge.description, 'icon': badge.icon})


def check_badges(user):
    '''Award any badges the user has now earned. Returns the new ones.'''
    ensure_badges()
    earned = []
    profile = get_or_create_profile(user)
    streak = current_streak(user)
    if HabitLog.objects.filter(habit__user=user).exists():
        award_badge(user, 'first_tick', earned)
    if streak >= 7:
        award_badge(user, 'streak_7', earned)
    if streak >= 30:
        award_badge(user, 'streak_30', earned)
    if level_for_xp(profile.total_xp)['level'] >= 5:
        award_badge(user, 'level_5', earned)
    if timezone.localtime().hour < 8 and HabitLog.objects.filter(habit__user=user, date=timezone.localdate()).exists():
        award_badge(user, 'early_bird', earned)
    habits = list(Habit.objects.filter(user=user, is_active=True))
    if habits:
        today = timezone.localdate()
        perfect = True
        for offset in range(7):
            day = today - timedelta(days=offset)
            done = HabitLog.objects.filter(habit__in=habits, date=day).count()
            if done < len(habits):
                perfect = False
                break
        if perfect:
            award_badge(user, 'perfect_week', earned)
    return earned


def badges_for_user(user):
    ensure_badges()
    earned_ids = set(UserBadge.objects.filter(user=user).values_list('badge_id', flat=True))
    result = []
    for badge in Badge.objects.all().order_by('id'):
        result.append({'code': badge.code, 'name': badge.name, 'description': badge.description, 'icon': badge.icon, 'earned': badge.id in earned_ids})
    return result


def profile_summary(user):
    profile = get_or_create_profile(user)
    info = level_for_xp(profile.total_xp)
    return {
        'username': user.username, 'total_xp': profile.total_xp,
        'level': info['level'], 'level_title': info['title'],
        'xp_into_level': info['xp_into_level'], 'xp_for_next_level': info['xp_for_next_level'],
        'xp_to_next_level': info['xp_to_next_level'], 'progress_percent': info['progress_percent'],
        'current_streak': current_streak(user), 'longest_streak': longest_streak(user),
        'streak_freezes': profile.streak_freezes, 'reminder_enabled': profile.reminder_enabled,
        'badges': badges_for_user(user),
    }


def weekly_xp(user, days=7):
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)
    rows = HabitLog.objects.filter(habit__user=user, date__gte=start, date__lte=today).values('date').annotate(xp=Sum('xp_earned'))
    by_date = {row['date']: row['xp'] or 0 for row in rows}
    return [{'date': str(start + timedelta(days=i)), 'xp': by_date.get(start + timedelta(days=i), 0)} for i in range(days)]
