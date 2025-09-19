from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Max
from core.models import Location
from ingest.models import SensorReading, HealthReport
from .predictor import predict_from_features
from django.conf import settings
import requests

@api_view(['GET'])
def heatmap_points(request):
    # Build heat points from latest sensor + health per location with meta
    points = []
    for loc in Location.objects.all():
        sr = SensorReading.objects.filter(location=loc).order_by('-ts').first()
        hr = HealthReport.objects.filter(location=loc).order_by('-date','-id').first()
        score, level = predict_from_features(
            pH=getattr(sr,'pH',None) if sr else None,
            turbidity=getattr(sr,'turbidity',None) if sr else None,
            chlorine=getattr(sr,'chlorine',None) if sr else None,
            new_cases=getattr(hr,'new_cases',None) if hr else None
        )
        points.append({
            'lat': loc.lat, 'lng': loc.lng, 'intensity': round(score, 3),
            'meta': {
                'code': loc.code,
                'name': getattr(loc, 'name', ''),
                'level': level,
                'new_cases': getattr(hr, 'new_cases', 0) if hr else 0,
                'pH': getattr(sr, 'pH', None) if sr else None,
                'turbidity': getattr(sr, 'turbidity', None) if sr else None,
                'chlorine': getattr(sr, 'chlorine', None) if sr else None,
            }
        })
    return Response({'points': points})

@api_view(['POST'])
def fetch_node_data(request):
    url = settings.NODE_API_URL
    if not url:
        return Response({'error': 'NODE_API_URL not configured in .env'}, status=400)
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        data = res.json()
        return Response({'source': url, 'data': data})
    except Exception as e:
        return Response({'error': str(e), 'source': url}, status=502)
