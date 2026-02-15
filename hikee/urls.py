from django.urls import path,include
from . import views
from rest_framework.routers import DefaultRouter
from .views import TrailViewSet

router = DefaultRouter()
router.register(r'trails', TrailViewSet)

urlpatterns = [
    path('main', views.index, name='index'),
    path('weather/', views.weather_view, name='weather'),
    path('location/', views.location_view, name='location'),
    path('', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('tours/', views.tours_list, name='tours_list'),
    path('tours/<int:tour_id>/', views.tour_detail, name='tour_detail'),
    path('api/weather/', views.weather_api, name='weather_api'),
    path('trails/', views.trails_view, name='trails'),
    path('trails/<int:trail_id>/', views.trail_detail, name='trail_detail'),
    path('save_location/', views.save_location, name='save_location'),
    path('api/locations/', views.locations_list_json, name='locations_list_json'),
     path('api/', include(router.urls)),
]
