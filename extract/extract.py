import json, os, time
from datetime import datetime, timezone
from pathlib import Path
import requests

SOURCES = {
    "weather": ("https://api.open-meteo.com/v1/forecast",
                "temperature_2m,relative_humidity_2m,precipitation"),
    "air_quality": ("https://air-quality-api.open-meteo.com/v1/air-quality",
                    "pm2_5,pm10"),
}
CITIES = {
    "bangkok": (13.7563, 100.5018),
    "chiang_mai": (18.7883, 98.9853),
    "phuket": (7.8804, 98.3923),
}
OUT_DIR = Path(os.getenv("OUT_DIR", "/data/landing"))

def fetch(url, hourly, lat, lon, retries=3):
    params = {"latitude": lat, "longitude": lon, "hourly": hourly,
              "timezone": "Asia/Bangkok", "forecast_days": 2}
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            print(f"attempt {attempt} failed: {e}")
            time.sleep(2 * attempt)
    raise RuntimeError("API failed after retries")

def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for source, (url, hourly) in SOURCES.items():
        for city, (lat, lon) in CITIES.items():
            data = fetch(url, hourly, lat, lon)
            data["city"] = city
            data["source"] = source
            data["extracted_at"] = ts
            path = OUT_DIR / f"{source}_{city}_{ts}.json"
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            print("saved", path)

if __name__ == "__main__":
    main()