from django.contrib import admin
from django.urls import path, include
from webapp.views import home

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('api/', include('ingest.urls')),
    path('api/', include('ml.urls')),
    path('', include('webapp.urls')),
]
