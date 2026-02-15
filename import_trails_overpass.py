import os
import django
import requests
from django.utils import timezone

# === Настраиваем Django окружение ===
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "shyngys.settings")  # <-- замени на свой проект (папка, где settings.py)
django.setup()

# Теперь можно импортировать модели
from hikee.models import Trail

# === Географические границы Казахстана ===
KZ_BOUNDS = {
    "south": 40.0,
    "north": 55.0,
    "west": 46.0,
    "east": 88.0
}

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def fetch_trails():
    query = f"""
    [out:json][timeout:1000];
    (
      relation["route"="hiking"]({KZ_BOUNDS['south']},{KZ_BOUNDS['west']},{KZ_BOUNDS['north']},{KZ_BOUNDS['east']});
    );
    out center;
    """

    print("📡 Fetching hiking routes from Overpass API...")
    response = requests.get(OVERPASS_URL, params={"data": query})
    response.raise_for_status()
    data = response.json()

    added, skipped = 0, 0

    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name", "Unnamed Route")
        desc = tags.get("description", tags.get("note", ""))
        difficulty = tags.get("sac_scale", "Unknown")
        lat = element.get("center", {}).get("lat", 0)
        lon = element.get("center", {}).get("lon", 0)

        if lat == 0 or lon == 0:
            skipped += 1
            continue

        obj, created = Trail.objects.get_or_create(
            name=name,
            defaults={
                "description": desc or "Hiking trail from OpenStreetMap",
                "location": f"{lat},{lon}",
                "difficulty": difficulty,
                "time_duration": "Unknown",
                "created_at": timezone.now(),
            }
        )

        if created:
            added += 1
        else:
            skipped += 1

    print(f"✅ Imported {added} new trails. Skipped {skipped} existing ones.")

def import_trails():
    try:
        fetch_trails()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    import_trails()

