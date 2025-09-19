from django.db import models
from django.contrib.auth.models import User
from core.models import Location

class SensorReading(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='sensor_readings')
    ts = models.DateTimeField(auto_now_add=True)
    pH = models.FloatField(null=True, blank=True, help_text="Water pH level (6.5-8.5 optimal)")
    turbidity = models.FloatField(null=True, blank=True, help_text="Water turbidity in NTU")
    EC = models.FloatField(null=True, blank=True, help_text="Electrical conductivity")
    temp = models.FloatField(null=True, blank=True, help_text="Water temperature in °C")
    chlorine = models.FloatField(null=True, blank=True, help_text="Chlorine residual in mg/L")
    battery = models.FloatField(null=True, blank=True, help_text="Sensor battery level")
    raw_json = models.JSONField(null=True, blank=True)
    
    class Meta:
        ordering = ['-ts']
        verbose_name = "Sensor Reading"
        verbose_name_plural = "Sensor Readings"

    def __str__(self):
        return f"{self.location.name} - {self.ts.strftime('%Y-%m-%d %H:%M')}"

class HealthReport(models.Model):
    REPORTER_CHOICES = [('ASHA','ASHA'),('CLINIC','CLINIC')]
    SYMPTOM_CHOICES = [
        ('DIARRHEA', 'Diarrhea'),
        ('VOMITING', 'Vomiting'),
        ('FEVER', 'Fever'),
        ('DEHYDRATION', 'Dehydration'),
        ('SKIN_RASH', 'Skin Rash'),
        ('RESPIRATORY', 'Respiratory'),
        ('OTHER', 'Other'),
    ]
    AGE_BAND_CHOICES = [
        ('0-5', '0-5 years'),
        ('6-18', '6-18 years'),
        ('19-60', '19-60 years'),
        ('60+', '60+ years'),
        ('ALL', 'All ages'),
    ]
    
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='health_reports')
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='health_reports')
    date = models.DateField()
    reporter_type = models.CharField(max_length=16, choices=REPORTER_CHOICES)
    symptom_cluster = models.CharField(max_length=64, choices=SYMPTOM_CHOICES, default='DIARRHEA')
    new_cases = models.IntegerField(default=0, help_text="Number of new cases reported")
    age_band = models.CharField(max_length=32, choices=AGE_BAND_CHOICES, default='ALL')
    referrals = models.IntegerField(default=0, help_text="Number of cases referred to higher facility")
    facility_id = models.CharField(max_length=128, null=True, blank=True)
    severity = models.CharField(max_length=20, choices=[
        ('MILD', 'Mild'),
        ('MODERATE', 'Moderate'),
        ('SEVERE', 'Severe'),
    ], default='MILD')
    notes = models.TextField(blank=True, help_text="Additional notes or observations")
    metadata = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('location','date','reporter_type','symptom_cluster','age_band')
        ordering = ['-date', '-created_at']
        verbose_name = "Health Report"
        verbose_name_plural = "Health Reports"

    def __str__(self):
        return f"{self.location.name} - {self.symptom_cluster} ({self.new_cases} cases) on {self.date}"

class Alert(models.Model):
    ALERT_TYPES = [
        ('WATER_QUALITY', 'Water Quality Alert'),
        ('DISEASE_OUTBREAK', 'Disease Outbreak Alert'),
        ('SENSOR_OFFLINE', 'Sensor Offline Alert'),
        ('HIGH_RISK', 'High Risk Area Alert'),
    ]
    SEVERITY_LEVELS = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='alerts')
    title = models.CharField(max_length=200)
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Alert"
        verbose_name_plural = "Alerts"

    def __str__(self):
        return f"{self.get_alert_type_display()} - {self.location.name} ({self.get_severity_display()})"
