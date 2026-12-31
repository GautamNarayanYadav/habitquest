from rest_framework.routers import DefaultRouter

from habits.views import HabitLogViewSet, HabitViewSet, LeaderboardViewSet, StatsViewSet

router = DefaultRouter()
router.register('habits', HabitViewSet, basename='habit')
router.register('habit-logs', HabitLogViewSet, basename='habit-log')
router.register('leaderboard', LeaderboardViewSet, basename='leaderboard')
router.register('stats', StatsViewSet, basename='stats')

urlpatterns = router.urls
