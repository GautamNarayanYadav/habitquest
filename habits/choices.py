DAY_CHOICES = [
    ('mon', 'Monday'), ('tue', 'Tuesday'), ('wed', 'Wednesday'),
    ('thu', 'Thursday'), ('fri', 'Friday'), ('sat', 'Saturday'), ('sun', 'Sunday'),
]
ALL_DAYS = 'mon,tue,wed,thu,fri,sat,sun'

# Cumulative XP needed to reach each level, with its title.
LEVEL_LADDER = [
    (1, 0, 'Beginner'), (2, 500, 'Fighter'), (3, 1500, 'Knight'),
    (4, 2000, 'Warrior'), (5, 3000, 'Champion'), (6, 4500, 'Hero'),
    (7, 6500, 'Master'), (8, 9000, 'Grandmaster'), (9, 12000, 'Legend'),
    (10, 16000, 'Mythic'),
]

BADGE_DEFINITIONS = [
    ('first_tick', 'First Tick', 'Complete your first habit', '🎯'),
    ('streak_7', '7-Day Streak', 'Keep a streak for 7 days', '🔥'),
    ('streak_30', '30-Day Streak', 'Keep a streak for 30 days', '🏆'),
    ('level_5', 'Level 5', 'Reach level 5, Champion', '⭐'),
    ('perfect_week', 'Perfect Week', 'Complete every habit for 7 days', '💎'),
    ('early_bird', 'Early Bird', 'Tick a habit before 8 AM', '🌅'),
]
