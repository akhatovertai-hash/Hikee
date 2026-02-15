import os
import django
import requests

# Настройка Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "shyngys.settings")
django.setup()

from hikee.models import Trail

# ✅ Overpass API запрос — маршруты и тропы в Казахстане
overpass_url = "https://overpass-api.de/api/interpreter"
overpass_query = """
[out:json][timeout:60];
area["ISO3166-1"="KZ"]->.searchArea;
way["highway"="path"](area.searchArea);
out center;
"""

response = requests.get(overpass_url, params={'data': overpass_query})
data = response.json()

count = 0

for element in data.get("elements", []):
    if "tags" in element:
        tags = element["tags"]
        name = tags.get("name", "Unnamed Trail")

        # ✅ Используем координаты центра пути
        if "center" in element:
            lat = element["center"]["lat"]
            lon = element["center"]["lon"]
        else:
            # Пропускаем, если нет центра
            continue

        Trail.objects.get_or_create(
            name=name,
            defaults={
                "latitude": lat,
                "longitude": lon,
                "difficulty": tags.get("sac_scale", None),
                "description": tags.get("description", "Trail from OpenStreetMap"),
                "time_duration": None,
            }
        )
        count += 1

print(f"✅ Imported {count} trails from Overpass API.")
