from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('vehicle/add/', views.add_vehicle, name='add_vehicle'),
    path('schedule/add/', views.add_schedule, name='add_schedule'),
    path('vehicle/<int:pk>/km/', views.update_km, name='update_km'),
    path('celery/run/', views.trigger_celery_now, name='trigger_celery_now'),
]
