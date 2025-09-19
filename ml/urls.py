from django.urls import path
from .views import heatmap_points, fetch_node_data
urlpatterns = [
    path('heatmap/', heatmap_points, name='heatmap'),
    path('fetch-node/', fetch_node_data, name='fetch-node'),
]
