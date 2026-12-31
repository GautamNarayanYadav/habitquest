from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Sum
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.helpers import get_or_create_profile
from habits.helpers import check_badges, current_streak, level_for_xp, weekly_xp
from habits.models import Habit, HabitLog
from habits.serializers import HabitLogSerializer, HabitSerializer, HabitWriteSerializer

DAY_CODES = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']


class HabitViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['name']
    ordering_fields = ['xp_value', 'created_at']

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return HabitWriteSerializer
        return HabitSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def today(self, request):
        '''Today habits for this weekday, each with its done status.'''
        today = timezone.localdate()
        code = DAY_CODES[today.weekday()]
        habits = [habit for habit in self.get_queryset().filter(is_active=True) if code in habit.days_of_week.split(',')]
        done_ids = set(HabitLog.objects.filter(habit__in=habits, date=today).values_list('habit_id', flat=True))
        data = []
        for habit in habits:
            item = HabitSerializer(habit).data
            item['done'] = habit.id in done_ids
            data.append(item)
        profile = get_or_create_profile(request.user)
        info = level_for_xp(profile.total_xp)
        return Response({'date': str(today), 'habits': data, 'total_xp': profile.total_xp, 'level': info['level'], 'level_title': info['title'], 'progress_percent': info['progress_percent'], 'xp_to_next_level': info['xp_to_next_level'], 'current_streak': current_streak(request.user)})

    @action(detail=True, methods=['post'])
    def tick(self, request, pk=None):
        '''Toggle today log for a habit and move the XP with it.'''
        habit = self.get_object()
        profile = get_or_create_profile(request.user)
        today = timezone.localdate()
        level_before = level_for_xp(profile.total_xp)['level']
        log = HabitLog.objects.filter(habit=habit, date=today).first()
        if log:
            xp_change = -log.xp_earned
            log.delete()
            done = False
        else:
            HabitLog.objects.create(habit=habit, date=today, xp_earned=habit.xp_value)
            xp_change = habit.xp_value
            done = True
        profile.total_xp = max(0, profile.total_xp + xp_change)
        profile.save(update_fields=['total_xp'])
        info = level_for_xp(profile.total_xp)
        new_badges = check_badges(request.user) if done else []
        return Response({'habit': habit.id, 'done': done, 'xp_change': xp_change, 'total_xp': profile.total_xp, 'level': info['level'], 'level_title': info['title'], 'level_up': info['level'] > level_before, 'progress_percent': info['progress_percent'], 'xp_to_next_level': info['xp_to_next_level'], 'current_streak': current_streak(request.user), 'new_badges': new_badges})


class HabitLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = HabitLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return HabitLog.objects.filter(habit__user=self.request.user).select_related('habit')


class LeaderboardViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        period = request.query_params.get('period', 'week')
        users = User.objects.filter(is_active=True).select_related('profile')
        rows = []
        if period == 'all':
            for user in users:
                xp = user.profile.total_xp if hasattr(user, 'profile') else 0
                rows.append((user, xp))
        else:
            since = timezone.localdate() - timedelta(days=6)
            totals = HabitLog.objects.filter(date__gte=since).values('habit__user_id').annotate(xp=Sum('xp_earned'))
            by_user = {row['habit__user_id']: row['xp'] or 0 for row in totals}
            for user in users:
                rows.append((user, by_user.get(user.id, 0)))
        rows.sort(key=lambda item: item[1], reverse=True)
        data = []
        for rank, (user, xp) in enumerate(rows, start=1):
            total_xp = user.profile.total_xp if hasattr(user, 'profile') else 0
            info = level_for_xp(total_xp)
            data.append({'rank': rank, 'username': user.username, 'xp': xp, 'total_xp': total_xp, 'level': info['level'], 'level_title': info['title'], 'current_streak': current_streak(user), 'is_me': user.id == request.user.id})
        return Response({'period': period, 'results': data})


class StatsViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def weekly(self, request):
        days = weekly_xp(request.user)
        return Response({'days': days, 'total_xp': sum(day['xp'] for day in days)})
