from django.contrib import admin
from .models import SensorReading, HealthReport
@admin.register(SensorReading)
class SensorReadingAdmin(admin.ModelAdmin):
    list_display = ('location','ts','pH','turbidity','EC','temp','chlorine','battery')
    list_filter = ('location','ts')
@admin.register(HealthReport)
class HealthReportAdmin(admin.ModelAdmin):
    list_display = ('location','date','reporter_type','symptom_cluster','new_cases')
    list_filter = ('reporter_type','date','symptom_cluster')
