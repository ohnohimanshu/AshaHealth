from rest_framework import serializers
from core.models import Location
from .models import SensorReading, HealthReport

class SensorTelemetrySerializer(serializers.Serializer):
    # Accepts either vendor keys or clean keys
    location_code = serializers.CharField(required=True)
    timestamp_utc = serializers.DateTimeField(required=False)
    pH = serializers.FloatField(required=False)
    turbidity = serializers.FloatField(required=False)
    EC = serializers.FloatField(required=False)
    temp = serializers.FloatField(required=False)
    chlorine = serializers.FloatField(required=False)
    battery = serializers.FloatField(required=False)
    raw = serializers.JSONField(required=False)

    def create(self, validated):
        try:
            loc = Location.objects.get(code=validated['location_code'])
        except Location.DoesNotExist:
            raise serializers.ValidationError("Unknown location_code")
        obj = SensorReading.objects.create(
            location=loc,
            pH=validated.get('pH'), turbidity=validated.get('turbidity'),
            EC=validated.get('EC'), temp=validated.get('temp'),
            chlorine=validated.get('chlorine'), battery=validated.get('battery'),
            raw_json=validated.get('raw')
        )
        return obj

class HealthReportSerializer(serializers.Serializer):
    date = serializers.DateField()
    location_code = serializers.CharField()
    reporter_type = serializers.ChoiceField(choices=['ASHA','CLINIC'])
    symptom_cluster = serializers.CharField(required=False, allow_blank=True, default='')
    new_cases = serializers.IntegerField(required=False, default=0)
    age_band = serializers.CharField(required=False, default='ALL')
    referrals = serializers.IntegerField(required=False, default=0)
    facility_id = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    # Clinic extras
    admissions_diarrhea_today = serializers.IntegerField(required=False)
    ORS_stock_days = serializers.IntegerField(required=False)
    IV_fluids_stock_days = serializers.IntegerField(required=False)
    chlorine_tabs_stock_days = serializers.IntegerField(required=False)

    def create(self, validated):
        try:
            loc = Location.objects.get(code=validated['location_code'])
        except Location.DoesNotExist:
            raise serializers.ValidationError("Unknown location_code")
        metadata = {}
        if validated['reporter_type'] == 'CLINIC':
            if 'admissions_diarrhea_today' in validated and 'new_cases' not in validated:
                validated['new_cases'] = validated.get('admissions_diarrhea_today', 0)
            if not validated.get('symptom_cluster'):
                validated['symptom_cluster'] = 'diarrhea'
            for k in ['ORS_stock_days','IV_fluids_stock_days','chlorine_tabs_stock_days']:
                if k in validated: metadata[k] = validated[k]
        obj = HealthReport.objects.create(
            location=loc,
            date=validated['date'],
            reporter_type=validated['reporter_type'],
            symptom_cluster=validated.get('symptom_cluster',''),
            new_cases=validated.get('new_cases',0),
            age_band=validated.get('age_band','ALL'),
            referrals=validated.get('referrals',0),
            facility_id=validated.get('facility_id'),
            metadata=metadata or None
        )
        return obj

class HealthReportModelSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source='location.code', read_only=True)
    class Meta:
        model = HealthReport
        fields = ['id','date','location_code','reporter_type','symptom_cluster','new_cases','age_band','referrals','facility_id','metadata']
