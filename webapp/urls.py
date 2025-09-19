from django.urls import path
from .views import home, upload_health, upload_sensor, map_view, dashboard, node_tester, minister_dashboard, user_map
urlpatterns = [
    path('upload/health/', upload_health, name='upload-health'),
    path('upload/sensor/', upload_sensor, name='upload-sensor'),
    path('map/', map_view, name='map-view'),
    path('dashboard/', dashboard, name='dashboard'),
    path('node/', node_tester, name='node-tester'),
    path('minister/dashboard/', minister_dashboard, name='minister-dashboard'),
    path('user/map/', user_map, name='user-map'),
    path('reports/', dashboard, name='reports-page'),  # placeholder, will render reports list
    path('sensors/', dashboard, name='sensors-page'),  # placeholder, will render sensors list
    path('locations/', dashboard, name='locations-page'),  # placeholder
]
