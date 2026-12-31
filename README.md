# HabitQuest

A gamified habit tracker — daily habits become quests. Tick a habit, earn XP,
level up from Beginner to Mythic, keep your streak alive, unlock badges and
compete with friends on the leaderboard.

Built with Django, Django REST Framework and JWT. The templates are only a
shell; every screen loads its data from the API with `fetch`.

## Features

- Register and JWT login, game profile with level, XP and streak summary
- Habits with XP value, days of week and reminder time
- Today screen: tick quests, +XP animation, level-up celebration
- Level ladder: Beginner, Fighter, Knight, Warrior, Champion, Hero, Master,
  Grandmaster, Legend, Mythic
- Streaks with a grace day, longest streak tracking
- Badges: first tick, 7-day and 30-day streak, level 5, perfect week, early bird
- Leaderboard for this week or all time, with podium and rank table
- Weekly XP chart, settings for reminders and theme
- Premium dark game theme with light/dark switch, mobile bottom navigation

## Tech Stack

- Python, Django, Django REST Framework, SimpleJWT
- PostgreSQL ready (SQLite by default), WhiteNoise, Gunicorn
- Django templates + vanilla JavaScript calling the REST API

## Setup

```bash
git clone https://github.com/GautamNarayanYadav/habitquest.git
cd habitquest
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://127.0.0.1:8000/ and login with the demo account:

- Username: `gautam`
- Password: `demo12345`

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/auth/register/` | Create account |
| POST | `/api/auth/login/` | JWT login |
| POST | `/api/auth/refresh/` | Refresh JWT |
| GET/PATCH | `/api/profile/` | Level, XP, streak, badges, settings |
| GET/POST | `/api/habits/` | List and create habits |
| GET/PATCH/DELETE | `/api/habits/<id>/` | One habit |
| GET | `/api/habits/today/` | Today quests with done status |
| POST | `/api/habits/<id>/tick/` | Tick or untick today, earn XP |
| GET | `/api/habit-logs/` | Your habit history |
| GET | `/api/leaderboard/?period=week` | Ranked players (`week` or `all`) |
| GET | `/api/stats/weekly/` | XP per day, last 7 days |

## Tests

```bash
python manage.py test
```

## Project Structure

```text
accounts/    Profile model, register, JWT login, profile summary
habits/      Habit, HabitLog, Badge models, game logic in helpers.py,
             choices.py for levels and badges, seed_demo command
config/      Settings and HTML page routes
templates/   Today, habits, leaderboard, profile, settings pages
static/      CSS and the small API helper script
```

## Author

Gautam Yadav — Python/Django Developer

- Portfolio: https://gautamyadav-portfolio.netlify.app/
- GitHub: https://github.com/GautamNarayanYadav

## License

MIT — see [LICENSE](LICENSE).
