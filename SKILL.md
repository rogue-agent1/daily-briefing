---
name: daily-briefing
description: Generate a daily briefing combining weather, market data, and tech news (Hacker News) in one summary. Use when asked for a morning briefing, daily summary, news roundup, or status update. No API keys needed.
---

# Daily Briefing

Aggregate weather, market data, and HN top stories into one clean summary.

## Quick Start

```bash
# Full briefing (default: San Francisco)
python scripts/briefing.py

# Custom location
python scripts/briefing.py --lat 40.7128 --lon -74.006 --location "New York, NY"

# Celsius
python scripts/briefing.py --unit celsius

# More HN stories
python scripts/briefing.py --hn-count 10

# JSON output (for automation)
python scripts/briefing.py --format json

# Skip sections
python scripts/briefing.py --no-markets --no-hn  # weather only
```

## Options

| Flag | Default | Description |
|------|---------|-------------|
| `--lat` | 37.7749 | Latitude |
| `--lon` | -122.4194 | Longitude |
| `--location` | San Francisco, CA | Display label |
| `--unit` | fahrenheit | Temperature unit |
| `--hn-count` | 5 | Number of HN stories |
| `--format` | text | Output format (text/json) |
| `--no-weather` | - | Skip weather section |
| `--no-markets` | - | Skip markets section |
| `--no-hn` | - | Skip HN section |

## Data Sources

- **Weather:** Open-Meteo (free, no key)
- **Markets:** Yahoo Finance (unofficial, no key)
- **News:** Hacker News API (free, no key)

## Integration

Works great with OpenClaw cron jobs for automated morning/evening briefings.
No dependencies beyond Python 3.10+ standard library.
