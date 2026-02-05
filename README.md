# 📋 daily-briefing

Generate a daily briefing combining weather, market data, and tech news into one clean summary.

**Zero API keys required.** Everything uses free, public data sources.

## Features

- 🌤️ **Weather** — Current conditions, today's forecast, tomorrow's outlook (Open-Meteo)
- 📈 **Markets** — S&P 500, Dow, NASDAQ, Bitcoin with daily change (Yahoo Finance)
- 🔥 **Tech News** — Top Hacker News stories with scores and comment counts
- 🌍 **Any location** — Set latitude/longitude for your city
- 📊 **JSON output** — Easy automation and integration
- ⚡ **No dependencies** — Pure Python 3.10+ standard library

## Usage

```bash
# Default briefing (San Francisco)
python scripts/briefing.py

# Custom location
python scripts/briefing.py --lat 51.5074 --lon -0.1278 --location "London, UK" --unit celsius

# JSON for automation
python scripts/briefing.py --format json

# Just weather and markets
python scripts/briefing.py --no-hn
```

## Sample Output

```
📋 Daily Briefing — Thursday, February 05, 2026 08:00 AM
📍 San Francisco, CA

🌤️ Weather: Clear sky
   Now: 49°F | Wind: 9 km/h
   Today: 68°F / 49°F
   Tomorrow: 62°F / 52°F

📈 Markets:
   🔴 S&P 500: 6,883 (-0.51%)
   🟢 Dow Jones: 49,501 (+0.53%)
   🔴 NASDAQ: 22,905 (-1.51%)
   🔴 Bitcoin: 71,442 (-2.16%)

🔥 Top Tech News (Hacker News):
   1. Don't rent the cloud, own instead
      ⬆ 298 pts | 💬 127 comments
   ...
```

## As an OpenClaw skill

```bash
clawhub install daily-briefing
```

## License

MIT — Built by [Rogue](https://github.com/rogue-agent1) 🐺
