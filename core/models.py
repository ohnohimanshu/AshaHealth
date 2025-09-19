from django.db import models

class Location(models.Model):
    LOCATION_TYPES = [
        ('VILLAGE', 'Village'),
        ('WARD', 'Ward'),
        ('BLOCK', 'Block'),
        ('DISTRICT', 'District'),
        ('STATE', 'State'),
    ]
    
    code = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    lat = models.FloatField()
    lng = models.FloatField()
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPES, default='VILLAGE')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    population = models.IntegerField(null=True, blank=True, help_text="Estimated population")
    water_source = models.CharField(max_length=100, blank=True, help_text="Primary water source")
    sanitation_coverage = models.FloatField(null=True, blank=True, help_text="Sanitation coverage percentage")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Location"
        verbose_name_plural = "Locations"

    def __str__(self): 
        return f"{self.name} ({self.code})"
    
    @property
    def risk_level(self):
        """Calculate current risk level based on recent data"""
        from ingest.models import SensorReading, HealthReport
        from ml.predictor import predict_for_location
        
        try:
            score, level = predict_for_location(self)
            return level
        except:
            return 'Unknown'
    
    @property
    def recent_cases_count(self):
        """Get count of recent cases in last 7 days"""
        from datetime import timedelta
        from django.utils import timezone
        from ingest.models import HealthReport
        
        week_ago = timezone.now().date() - timedelta(days=7)
        return HealthReport.objects.filter(
            location=self, 
            date__gte=week_ago
        ).aggregate(
            total=models.Sum('new_cases')
        )['total'] or 0
