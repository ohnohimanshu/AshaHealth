from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import SensorTelemetrySerializer, HealthReportSerializer, HealthReportModelSerializer
from .models import HealthReport, SensorReading

@api_view(['POST'])
def sensors_telemetry(request):
    data = request.data
    many = isinstance(data, list)
    ser = SensorTelemetrySerializer(data=data, many=many)
    ser.is_valid(raise_exception=True)
    if many:
        created = 0
        for item in ser.validated_data:
            SensorTelemetrySerializer().create(item); created += 1
        return Response({'created': created}, status=status.HTTP_201_CREATED)
    obj = ser.save()
    return Response({'id': obj.id}, status=status.HTTP_201_CREATED)

@api_view(['POST','GET'])
def health_reports(request):
    if request.method == 'POST':
        data = request.data
        many = isinstance(data, list)
        ser = HealthReportSerializer(data=data, many=many)
        ser.is_valid(raise_exception=True)
        if many:
            created = 0
            for item in ser.validated_data:
                HealthReportSerializer().create(item); created += 1
            return Response({'created': created}, status=status.HTTP_201_CREATED)
        obj = ser.save()
        return Response({'id': obj.id}, status=status.HTTP_201_CREATED)
    qs = HealthReport.objects.select_related('location').order_by('-date','-id')[:200]
    return Response(HealthReportModelSerializer(qs, many=True).data)
