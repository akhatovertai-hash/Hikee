from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Tour,UserLocation
import requests
from django.conf import settings
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.views.decorators.http import require_GET
from rest_framework import viewsets
from .models import Trail
from .serializers import TrailSerializer
import json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils import timezone


def trails_view(request):
    trails = Trail.objects.all()
    return render(request, "main/trails.html", {"trails": trails})


class TrailViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Trail.objects.all()
    serializer_class = TrailSerializer


def index(request):
    return render(request, 'main/index.html')

def trail_detail(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)
    return render(request, 'main/trail_detail.html', {'trail': trail})

def weather_view(request):
    city = request.GET.get("city", "Aktau")
    api_key = settings.OPENWEATHER_API_KEY
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "units": "metric", "appid": api_key, "lang": "ru"}

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        context = {
            "city": data["name"],
            "temperature": round(data["main"]["temp"], 2),
            "feels_like": round(data["main"]["feels_like"], 2),
            "humidity": data["main"]["humidity"],
            "wind_speed": data["wind"]["speed"],
            "condition": data["weather"][0]["description"],
            "icon": data["weather"][0]["icon"],
        }
    except requests.exceptions.RequestException:
        context = {"error": "Не удалось получить данные. Проверьте название города."}

    return render(request, "main/weather.html", context)



def location_view(request):
    return render(request, 'main/location.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Имя пользователя уже занято.')
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        messages.success(request, 'Регистрация прошла успешно! Теперь войдите.')
        return redirect('login')

    return render(request, 'main/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')
            return redirect('login')

    return render(request, 'main/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

def reset_password_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        if User.objects.filter(email=email).exists():
            messages.success(request, 'Ссылка для сброса пароля отправлена на почту (фейк-демо).')
        else:
            messages.error(request, 'Пользователь с такой почтой не найден.')
    return render(request, 'main/reset_password.html')

def tours_list(request):
    tours = Tour.objects.all().order_by('date')
    name = request.GET.get
    print(name)
    return render(request, 'main/tours_list.html', {'tours': tours})

def tour_detail(request, tour_id):
    tour = get_object_or_404(Tour, id=tour_id)
    return render(request, 'main/tour_detail.html', {'tour': tour})


@require_GET

def weather_api(request):
    key = settings.OPENWEATHER_KEY
    if not key:
        return JsonResponse({'error': 'OPENWEATHER_KEY not configured'}, status=500)

    q = request.GET.get('q')
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')

    try:
        # если указан город — сначала геокодируем в координаты (OpenWeather geocoding)
        if q and not (lat and lon):
            geourl = 'http://api.openweathermap.org/geo/1.0/direct'
            gr = requests.get(geourl, params={'q': q, 'limit': 1, 'appid': key}, timeout=8)
            gr.raise_for_status()
            gj = gr.json()
            if not gj:
                return JsonResponse({'error': 'Место не найдено'}, status=404)
            lat = gj[0]['lat']
            lon = gj[0]['lon']

        if not (lat and lon):
            return JsonResponse({'error': 'Укажите q (город) или lat & lon'}, status=400)

        # One Call — текущая + hourly + daily
        ow_url = 'https://api.openweathermap.org/data/2.5/onecall'
        params = {
            'lat': lat, 'lon': lon,
            'exclude': 'minutely,alerts',
            'units': 'metric',  # можно parameterize
            'appid': key,
        }
        r = requests.get(ow_url, params=params, timeout=10)
        r.raise_for_status()
        data = r.json()

        # Возвращаем упрощённую полезную структуру
        result = {
            'lat': float(lat),
            'lon': float(lon),
            'timezone': data.get('timezone'),
            'current': data.get('current', {}),
            'hourly': data.get('hourly', [])[:24],
            'daily': data.get('daily', [])[:7],
        }
        return JsonResponse(result)
    except requests.RequestException as e:
        return JsonResponse({'error': 'Ошибка при обращении к OpenWeather: ' + str(e)}, status=500)

@csrf_exempt
@csrf_exempt
def save_location(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            latitude = data.get('latitude')
            longitude = data.get('longitude')
            accuracy = data.get('accuracy')
            device_id = data.get('device_id')

            if latitude is None or longitude is None:
                return JsonResponse({'status': 'error', 'message': 'Missing coordinates'}, status=400)

            user = request.user if request.user.is_authenticated else None

            UserLocation.objects.create(
                user=user,
                device_id=device_id,
                latitude=latitude,
                longitude=longitude,
                accuracy=accuracy,
                timestamp=timezone.now()
            )

            return JsonResponse({'status': 'success'})
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'invalid method'}, status=405)
def locations_list_json(request):
    
    limit = int(request.GET.get('limit', 50))
    qs = UserLocation.objects.all()[:limit]
    # можно добавить filter по user если передан параметр и пользователь имеет право
    result = []
    for loc in qs:
        result.append({
            'id': loc.id,
            'lat': loc.latitude,
            'lon': loc.longitude,
            'accuracy': loc.accuracy,
            'timestamp': loc.timestamp.isoformat(),
            'owner': loc.owner_label(),
        })
    return JsonResponse({'locations': result})
