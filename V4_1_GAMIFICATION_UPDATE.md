# Algeria Reads v4.1 — Gamification & Winners Cards

## Added

- Professional PNG cards for daily, weekly, and monthly Top 10 announcements.
- Automatic Arabic RTL shaping in generated cards.
- Persistent `winner_awards` history for every published ranking.
- Competition badges:
  - Top 10 debut
  - First-place winner
  - Weekly champion
  - Monthly champion
- Hall of Fame now uses historical awards instead of only the current ranking.
- Safe fallback: if image generation fails, the bot publishes the normal text leaderboard.
- Friday weekly competition remains Friday through Thursday.

## Setup

```powershell
pip install -r requirements.txt
alembic upgrade head
python main.py
```
