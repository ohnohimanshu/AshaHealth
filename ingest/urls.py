from django.urls import path
from . import views
urlpatterns = [
    path('sensors/telemetry/', views.sensors_telemetry, name='sensors-telemetry'),
    path('health/reports/', views.health_reports, name='health-reports'),
]
