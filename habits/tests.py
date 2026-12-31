from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import Profile
from habits.helpers import current_streak, level_for_xp, longest_streak
from habits.models import Habit, HabitLog, UserBadge


class HabitQuestTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='gautam', password='demo12345')
        self.profile = Profile.objects.create(user=self.user, total_xp=2900)
        self.habit = Habit.objects.create(user=self.user, name='Morning workout', xp_value=50)
        self.client.force_authenticate(self.user)
        self.today = timezone.localdate()

    def add_log(self, days_ago, habit=None):
        return HabitLog.objects.create(habit=habit or self.habit, date=self.today - timedelta(days=days_ago), xp_earned=50)

    def test_level_ladder(self):
        self.assertEqual(level_for_xp(0)['level'], 1)
        self.assertEqual(level_for_xp(2900)['level'], 4)
        self.assertEqual(level_for_xp(3000)['title'], 'Champion')
        self.assertEqual(level_for_xp(99999)['level'], 10)

    def test_create_and_list_own_habits(self):
        response = self.client.post('/api/habits/', {'name': 'Read 10 pages', 'xp_value': 20}, format='json')
        self.assertEqual(response.status_code, 201)
        listed = self.client.get('/api/habits/')
        self.assertEqual(listed.data['count'], 2)

    def test_other_users_habit_is_hidden(self):
        other = User.objects.create_user(username='other', password='demo12345')
        secret = Habit.objects.create(user=other, name='Secret', xp_value=10)
        self.assertEqual(self.client.get(f'/api/habits/{secret.id}/').status_code, 404)
        self.assertEqual(self.client.post(f'/api/habits/{secret.id}/tick/', {}, format='json').status_code, 404)

    def test_invalid_days_rejected(self):
        response = self.client.post('/api/habits/', {'name': 'Bad', 'xp_value': 10, 'days_of_week': 'mon,funday'}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_update_and_delete_habit(self):
        patched = self.client.patch(f'/api/habits/{self.habit.id}/', {'xp_value': 60}, format='json')
        self.assertEqual(patched.data['xp_value'], 60)
        self.assertEqual(self.client.delete(f'/api/habits/{self.habit.id}/').status_code, 204)

    def test_today_endpoint_shows_done_status(self):
        self.add_log(0)
        response = self.client.get('/api/habits/today/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['habits'][0]['done'])
        self.assertEqual(response.data['level'], 4)

    def test_tick_adds_xp_and_untick_removes_it(self):
        ticked = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertTrue(ticked.data['done'])
        self.assertEqual(ticked.data['xp_change'], 50)
        self.assertEqual(ticked.data['total_xp'], 2950)
        unticked = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertFalse(unticked.data['done'])
        self.assertEqual(unticked.data['total_xp'], 2900)
        self.assertEqual(HabitLog.objects.count(), 0)

    def test_tick_can_level_up(self):
        self.profile.total_xp = 2980
        self.profile.save()
        response = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertTrue(response.data['level_up'])
        self.assertEqual(response.data['level'], 5)
        codes = [badge['code'] for badge in response.data['new_badges']]
        self.assertIn('level_5', codes)

    def test_first_tick_badge_awarded_once(self):
        first = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertIn('first_tick', [badge['code'] for badge in first.data['new_badges']])
        self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        again = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertNotIn('first_tick', [badge['code'] for badge in again.data['new_badges']])
        self.assertEqual(UserBadge.objects.filter(user=self.user, badge__code='first_tick').count(), 1)

    def test_current_streak_with_grace_day(self):
        for days_ago in range(1, 8):
            self.add_log(days_ago)
        self.assertEqual(current_streak(self.user), 7)

    def test_current_streak_breaks_on_gap(self):
        self.add_log(0)
        self.add_log(2)
        self.assertEqual(current_streak(self.user), 1)

    def test_longest_streak(self):
        for days_ago in [10, 9, 8, 5, 4, 3, 2]:
            self.add_log(days_ago)
        self.assertEqual(longest_streak(self.user), 4)

    def test_streak_badge_on_tick(self):
        for days_ago in range(1, 7):
            self.add_log(days_ago)
        response = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertEqual(response.data['current_streak'], 7)
        self.assertIn('streak_7', [badge['code'] for badge in response.data['new_badges']])

    def test_leaderboard_all_time_order(self):
        friend = User.objects.create_user(username='indrajeet', password='demo12345')
        Profile.objects.create(user=friend, total_xp=3400)
        response = self.client.get('/api/leaderboard/?period=all')
        results = response.data['results']
        self.assertEqual(results[0]['username'], 'indrajeet')
        self.assertTrue(results[1]['is_me'])

    def test_leaderboard_week_uses_recent_logs(self):
        friend = User.objects.create_user(username='priya', password='demo12345')
        Profile.objects.create(user=friend, total_xp=9000)
        friend_habit = Habit.objects.create(user=friend, name='Yoga', xp_value=10)
        HabitLog.objects.create(habit=friend_habit, date=self.today - timedelta(days=30), xp_earned=500)
        self.add_log(0)
        response = self.client.get('/api/leaderboard/?period=week')
        self.assertEqual(response.data['results'][0]['username'], 'gautam')
        self.assertEqual(response.data['results'][0]['xp'], 50)

    def test_weekly_stats_zero_filled(self):
        self.add_log(0)
        self.add_log(2)
        response = self.client.get('/api/stats/weekly/')
        self.assertEqual(len(response.data['days']), 7)
        self.assertEqual(response.data['total_xp'], 100)
        self.assertEqual(response.data['days'][-1]['xp'], 50)

    def test_profile_badges_earned_and_locked(self):
        self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        response = self.client.get('/api/profile/')
        badges = {badge['code']: badge['earned'] for badge in response.data['badges']}
        self.assertTrue(badges['first_tick'])
        self.assertFalse(badges['streak_30'])

    def test_habit_logs_are_own_only(self):
        other = User.objects.create_user(username='other', password='demo12345')
        other_habit = Habit.objects.create(user=other, name='Secret', xp_value=10)
        HabitLog.objects.create(habit=other_habit, date=self.today, xp_earned=10)
        self.add_log(0)
        response = self.client.get('/api/habit-logs/')
        self.assertEqual(response.data['count'], 1)

    def test_perfect_week_badge(self):
        second = Habit.objects.create(user=self.user, name='Drink water', xp_value=10)
        for days_ago in range(1, 7):
            self.add_log(days_ago)
            HabitLog.objects.create(habit=second, date=self.today - timedelta(days=days_ago), xp_earned=10)
        HabitLog.objects.create(habit=second, date=self.today, xp_earned=10)
        response = self.client.post(f'/api/habits/{self.habit.id}/tick/', {}, format='json')
        self.assertIn('perfect_week', [badge['code'] for badge in response.data['new_badges']])
