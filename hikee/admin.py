from django.contrib import admin
from .models import Tour
from .models import Trail,UserLocation

admin.site.register(Tour)
@admin.register(Trail)
class TrailAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "length_km", "time_duration", "difficulty")
    list_filter = ("difficulty", "region")
    search_fields = ("name", "location", "region")
    ordering = ("name",)
admin.site.register(UserLocation)
# Register your models here.
