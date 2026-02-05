#!/usr/bin/env python3
"""
daily-briefing: Aggregate weather, tech news, and market data into one summary.
Designed for AI agents to generate morning/evening briefings.
"""

import argparse
import json
import sys
from datetime import datetime, timezone
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError


def fetch_json(url: str, timeout: int = 15) -> dict:
    """Fetch JSON from a URL."""
    req = Request(url, headers={"User-Agent": "daily-briefing/1.0"})
    try:
        with urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (URLError, HTTPError) as e:
        return {"error": str(e)}


def get_weather(lat: float, lon: float, unit: str = "fahrenheit") -> dict:
    """Get current weather from Open-Meteo."""
    temp_unit = "fahrenheit" if unit == "fahrenheit" else "celsius"
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&current_weather=true"
        f"&temperature_unit={temp_unit}"
        f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode"
        f"&forecast_days=2"
        f"&timezone=auto"
    )
    data = fetch_json(url)
    if "error" in data:
        return {"error": data["error"]}
    
    cw = data.get("current_weather", {})
    daily = data.get("daily", {})
    
    # Weather code descriptions
    wmo_codes = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Foggy", 48: "Rime fog", 51: "Light drizzle", 53: "Moderate drizzle",
        55: "Dense drizzle", 61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
        71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow", 80: "Slight showers",
        81: "Moderate showers", 82: "Violent showers", 95: "Thunderstorm",
        96: "Thunderstorm + hail", 99: "Thunderstorm + heavy hail"
    }
    
    return {
        "temperature": cw.get("temperature"),
        "unit": "°F" if unit == "fahrenheit" else "°C",
        "windspeed": cw.get("windspeed"),
        "condition": wmo_codes.get(cw.get("weathercode", -1), "Unknown"),
        "today_high": daily.get("temperature_2m_max", [None])[0],
        "today_low": daily.get("temperature_2m_min", [None])[0],
        "today_precip": daily.get("precipitation_sum", [None])[0],
        "tomorrow_high": daily.get("temperature_2m_max", [None, None])[1] if len(daily.get("temperature_2m_max", [])) > 1 else None,
        "tomorrow_low": daily.get("temperature_2m_min", [None, None])[1] if len(daily.get("temperature_2m_min", [])) > 1 else None,
    }


def get_hn_top(count: int = 5) -> list:
    """Get top HN stories."""
    ids_data = fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")
    if isinstance(ids_data, dict) and "error" in ids_data:
        return [{"error": ids_data["error"]}]
    
    stories = []
    for sid in ids_data[:count]:
        story = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
        if story and not isinstance(story, dict) or "error" not in story:
            stories.append({
                "title": story.get("title", ""),
                "url": story.get("url", f"https://news.ycombinator.com/item?id={sid}"),
                "score": story.get("score", 0),
                "comments": story.get("descendants", 0),
                "id": sid,
            })
    return stories


def get_market_snapshot() -> list:
    """Get key market indices from Yahoo Finance (unofficial)."""
    symbols = [
        ("^GSPC", "S&P 500"),
        ("^DJI", "Dow Jones"),
        ("^IXIC", "NASDAQ"),
        ("BTC-USD", "Bitcoin"),
    ]
    results = []
    for sym, name in symbols:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1d&interval=1d"
        data = fetch_json(url)
        try:
            result = data["chart"]["result"][0]
            meta = result["meta"]
            price = meta.get("regularMarketPrice", 0)
            prev_close = meta.get("chartPreviousClose", meta.get("previousClose", 0))
            change_pct = ((price - prev_close) / prev_close * 100) if prev_close else 0
            results.append({
                "name": name,
                "symbol": sym,
                "price": round(price, 2),
                "change_pct": round(change_pct, 2),
                "currency": meta.get("currency", "USD"),
            })
        except (KeyError, IndexError, TypeError):
            results.append({"name": name, "symbol": sym, "error": "unavailable"})
    return results


def format_briefing(weather: dict, hn: list, markets: list, location: str, fmt: str = "text") -> str:
    """Format the briefing output."""
    now = datetime.now().strftime("%A, %B %d, %Y %I:%M %p")
    
    if fmt == "json":
        return json.dumps({
            "timestamp": now,
            "location": location,
            "weather": weather,
            "tech_news": hn,
            "markets": markets,
        }, indent=2)
    
    lines = []
    lines.append(f"📋 Daily Briefing — {now}")
    lines.append(f"📍 {location}")
    lines.append("")
    
    # Weather
    if "error" not in weather:
        lines.append(f"🌤️ Weather: {weather['condition']}")
        lines.append(f"   Now: {weather['temperature']}{weather['unit']} | Wind: {weather['windspeed']} km/h")
        lines.append(f"   Today: {weather['today_high']}{weather['unit']} / {weather['today_low']}{weather['unit']}")
        if weather.get("today_precip") and weather["today_precip"] > 0:
            lines.append(f"   ☔ Precipitation: {weather['today_precip']}mm")
        if weather.get("tomorrow_high"):
            lines.append(f"   Tomorrow: {weather['tomorrow_high']}{weather['unit']} / {weather['tomorrow_low']}{weather['unit']}")
    else:
        lines.append(f"🌤️ Weather: unavailable ({weather['error']})")
    lines.append("")
    
    # Markets
    lines.append("📈 Markets:")
    for m in markets:
        if "error" in m:
            lines.append(f"   {m['name']}: unavailable")
        else:
            arrow = "🟢" if m["change_pct"] >= 0 else "🔴"
            sign = "+" if m["change_pct"] >= 0 else ""
            if m["price"] > 1000:
                price_str = f"{m['price']:,.0f}"
            else:
                price_str = f"{m['price']:,.2f}"
            lines.append(f"   {arrow} {m['name']}: {price_str} ({sign}{m['change_pct']}%)")
    lines.append("")
    
    # HN
    lines.append("🔥 Top Tech News (Hacker News):")
    for i, s in enumerate(hn, 1):
        if "error" in s:
            continue
        lines.append(f"   {i}. {s['title']}")
        lines.append(f"      ⬆ {s['score']} pts | 💬 {s['comments']} comments")
    
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        prog="daily-briefing",
        description="Generate a daily briefing with weather, news, and market data"
    )
    parser.add_argument("--lat", type=float, default=37.7749, help="Latitude (default: SF)")
    parser.add_argument("--lon", type=float, default=-122.4194, help="Longitude (default: SF)")
    parser.add_argument("--location", default="San Francisco, CA", help="Location label")
    parser.add_argument("--unit", choices=["fahrenheit", "celsius"], default="fahrenheit")
    parser.add_argument("--hn-count", type=int, default=5, help="Number of HN stories")
    parser.add_argument("--format", "-f", choices=["text", "json"], default="text")
    parser.add_argument("--no-weather", action="store_true", help="Skip weather")
    parser.add_argument("--no-markets", action="store_true", help="Skip markets")
    parser.add_argument("--no-hn", action="store_true", help="Skip HN")
    
    args = parser.parse_args()
    
    weather = {} if args.no_weather else get_weather(args.lat, args.lon, args.unit)
    hn = [] if args.no_hn else get_hn_top(args.hn_count)
    markets = [] if args.no_markets else get_market_snapshot()
    
    print(format_briefing(weather, hn, markets, args.location, args.format))


if __name__ == "__main__":
    main()
