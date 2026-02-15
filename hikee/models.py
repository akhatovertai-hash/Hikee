from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.conf import settings

User = settings.AUTH_USER_MODEL

class Tour(models.Model):
    title = models.CharField(max_length=100, verbose_name="Название тура")
    location = models.CharField(max_length=100, verbose_name="Место проведения")
    date = models.DateField(verbose_name="Дата похода")
    description = models.TextField(verbose_name="Описание")
    difficulty = models.CharField(
        max_length=50,
        choices=[('Легкий', 'Легкий'), ('Средний', 'Средний'), ('Сложный', 'Сложный')],
        default='Средний'
    )
    organizer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    image = models.ImageField(upload_to='tours/', blank=True, null=True)

    def __str__(self):
        return self.title



class Trail(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Лёгкий'),
        ('moderate', 'Средний'),
        ('hard', 'Сложный'),
    ]

    name = models.CharField(max_length=200, verbose_name="Название маршрута")
    description = models.TextField(verbose_name="Описание")
    location = models.CharField(max_length=200, default="Казахстан", verbose_name="Местоположение")
    region = models.CharField(max_length=150, blank=True, null=True, verbose_name="Регион / область")

    # Географические данные
    latitude = models.FloatField(null=True, blank=True, verbose_name="Широта")
    longitude = models.FloatField(null=True, blank=True, verbose_name="Долгота")

    # Характеристики маршрута
    length_km = models.FloatField(default=0.0, verbose_name="Протяжённость (км)")
    time_duration = models.CharField(max_length=50, default="Не указано", verbose_name="Продолжительность")
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='moderate', verbose_name="Сложность",null=True, blank=True,)

    # Дополнительные данные
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = "Маршрут"
        verbose_name_plural = "Маршруты"

    def __str__(self):
        return f"{self.name} ({self.location})"

    def short_description(self):
        """Возвращает короткое описание для списков"""
        return (self.description[:120] + "...") if len(self.description) > 120 else self.description

    def map_url(self):
        """Ссылка для карты"""
        if self.latitude and self.longitude:
            return f"https://www.google.com/maps?q={self.latitude},{self.longitude}"
        return None



class UserLocation(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='locations')
    device_id = models.CharField(max_length=128, null=True, blank=True)  # для анонимных устройств
    latitude = models.FloatField()
    longitude = models.FloatField()
    accuracy = models.FloatField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-timestamp']

    def owner_label(self):
        """
        Безопасная подпись — не показываем email, только имя/username.
        """
        if self.user:
            if getattr(self.user, 'get_full_name', None):
                name = self.user.get_full_name()
                if name:
                    return name
            return getattr(self.user, 'username', 'User')
        if self.device_id:
            return f'Device {self.device_id[:6]}'  # короткий id
        return "Anonymous"
    
    def __str__(self):
        return f"{self.latitude:.5f},{self.longitude:.5f} — {self.owner_label()} @ {self.timestamp:%Y-%m-%d %H:%M}"
