import os
import django

# Укажи путь к своему settings.py
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shyngys.settings')
django.setup()

from hikee.models import Trail

for trail in Trail.objects.all():
    if trail.location and ',' in trail.location:
        try:
            lat_str, lon_str = trail.location.split(',')
            trail.latitude = float(lat_str.strip())
            trail.longitude = float(lon_str.strip())
            trail.save()
            print(f"✅ Updated {trail.name}: lat={trail.latitude}, lon={trail.longitude}")
        except ValueError:
            print(f"⚠️ Could not parse location for {trail.name}: {trail.location}")
