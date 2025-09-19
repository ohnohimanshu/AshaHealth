from django.shortcuts import render, redirect
from django.contrib import messages
from django import forms
from core.models import Location
from ingest.models import HealthReport, SensorReading
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.db.models import Sum
from ml.predictor import predict_for_location
from functools import wraps


def role_required(*allowed_roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            role = getattr(getattr(request.user, 'profile', None), 'role', None)
            if role in allowed_roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'Permission denied for this role')
            return redirect('/')
        return _wrapped
    return decorator

def home(request):
    return render(request, 'home.html')

class HealthForm(forms.Form):
    from ingest.models import HealthReport
    
    date = forms.DateField(
        widget=forms.DateInput(attrs={'type':'date', 'class': 'input input-bordered w-full'}),
        help_text="Date of health report"
    )
    location_code = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'input input-bordered w-full', 'placeholder': 'Enter location code'}),
        help_text="Location code (e.g., VIL001, WARD001)"
    )
    reporter_type = forms.ChoiceField(
        choices=[('ASHA','ASHA Worker'),('CLINIC','Clinic')],
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'})
    )
    symptom_cluster = forms.ChoiceField(
        choices=HealthReport.SYMPTOM_CHOICES,
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'}),
        initial='DIARRHEA'
    )
    new_cases = forms.IntegerField(
        required=False, 
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0'}),
        help_text="Number of new cases reported"
    )
    age_band = forms.ChoiceField(
        choices=HealthReport.AGE_BAND_CHOICES,
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'}),
        initial='ALL'
    )
    severity = forms.ChoiceField(
        choices=HealthReport._meta.get_field('severity').choices,
        widget=forms.Select(attrs={'class': 'select select-bordered w-full'}),
        initial='MILD'
    )
    referrals = forms.IntegerField(
        required=False, 
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0'}),
        help_text="Cases referred to higher facility"
    )
    facility_id = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'input input-bordered w-full', 'placeholder': 'Facility ID'}),
        help_text="Health facility identifier"
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'textarea textarea-bordered w-full', 'rows': 3, 'placeholder': 'Additional notes or observations'}),
        help_text="Additional observations"
    )
    ORS_stock_days = forms.IntegerField(
        required=False, 
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0'}),
        help_text="ORS stock remaining (days)"
    )
    IV_fluids_stock_days = forms.IntegerField(
        required=False, 
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0'}),
        help_text="IV fluids stock remaining (days)"
    )
    chlorine_tabs_stock_days = forms.IntegerField(
        required=False, 
        min_value=0,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0'}),
        help_text="Chlorine tablets stock remaining (days)"
    )

class SensorForm(forms.Form):
    location_code = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'input input-bordered w-full', 'placeholder': 'Enter location code'}),
        help_text="Location code for sensor reading"
    )
    pH = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '7.0', 'step': '0.1'}),
        help_text="Water pH level (6.5-8.5 optimal)"
    )
    turbidity = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '1.0', 'step': '0.1'}),
        help_text="Turbidity in NTU (lower is better)"
    )
    EC = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '500', 'step': '1'}),
        help_text="Electrical conductivity (μS/cm)"
    )
    temp = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '25.0', 'step': '0.1'}),
        help_text="Water temperature (°C)"
    )
    chlorine = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '0.5', 'step': '0.01'}),
        help_text="Chlorine residual (mg/L, 0.2-2.0 optimal)"
    )
    battery = forms.FloatField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'input input-bordered w-full', 'placeholder': '85', 'step': '1'}),
        help_text="Sensor battery level (%)"
    )

@login_required
def upload_health(request):
    if request.method == 'POST':
        form = HealthForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                loc = Location.objects.get(code=cd['location_code'])
            except Location.DoesNotExist:
                messages.error(request, 'Unknown location code')
                return redirect('upload-health')
            
            # Prepare metadata
            meta = {}
            for k in ['ORS_stock_days','IV_fluids_stock_days','chlorine_tabs_stock_days']:
                if cd.get(k) is not None: 
                    meta[k] = cd.get(k)
            
            # Create health report with enhanced fields
            report = HealthReport.objects.create(
                location=loc, 
                reporter=request.user,
                date=cd['date'], 
                reporter_type=cd['reporter_type'],
                symptom_cluster=cd.get('symptom_cluster') or 'DIARRHEA',
                new_cases=cd.get('new_cases') or 0,
                age_band=cd.get('age_band') or 'ALL',
                severity=cd.get('severity') or 'MILD',
                referrals=cd.get('referrals') or 0,
                facility_id=cd.get('facility_id') or None,
                notes=cd.get('notes') or '',
                metadata=meta or None
            )
            
            # Generate early warning indicators
            from ml.predictor import get_early_warning_indicators
            indicators = get_early_warning_indicators(loc)
            
            if indicators:
                for indicator in indicators:
                    if indicator['severity'] in ['HIGH', 'CRITICAL']:
                        messages.warning(request, f"⚠️ {indicator['message']}")
            
            messages.success(request, f'Health report saved successfully! Report ID: {report.id}')
            return redirect('upload-health')
    else:
        form = HealthForm()
    
    recent = HealthReport.objects.select_related('location').order_by('-date','-id')[:10]
    return render(request, 'upload_health.html', {'form': form, 'recent': recent})

@login_required
def upload_sensor(request):
    if request.method == 'POST':
        form = SensorForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            try:
                loc = Location.objects.get(code=cd['location_code'])
            except Location.DoesNotExist:
                messages.error(request, 'Unknown location code')
                return redirect('upload-sensor')
            SensorReading.objects.create(
                location=loc,
                pH=cd.get('pH'), turbidity=cd.get('turbidity'), EC=cd.get('EC'),
                temp=cd.get('temp'), chlorine=cd.get('chlorine'), battery=cd.get('battery')
            )
            messages.success(request, 'Sensor reading saved')
            return redirect('upload-sensor')
    else:
        form = SensorForm()
    recent = SensorReading.objects.select_related('location').order_by('-ts','-id')[:10]
    return render(request, 'upload_sensor.html', {'form': form, 'recent': recent})

def map_view(request):
    return render(request, 'map.html')

def dashboard(request):
    today = timezone.localdate()
    from datetime import timedelta
    from django.db.models import Count, Avg, Q
    
    # Enhanced KPIs
    kpis = {
        'total_locations': Location.objects.filter(is_active=True).count(),
        'today_reports': HealthReport.objects.filter(date=today).count(),
        'today_sensors': SensorReading.objects.filter(ts__date=today).count(),
        'total_cases_today': HealthReport.objects.filter(date=today).aggregate(total=Sum('new_cases'))['total'] or 0,
        'total_cases_week': HealthReport.objects.filter(date__gte=today-timedelta(days=7)).aggregate(total=Sum('new_cases'))['total'] or 0,
        'alerts': {'Green': 0, 'Yellow': 0, 'Orange': 0, 'Red': 0},
        'high_risk_locations': 0,
        'sensor_offline': 0,
    }
    
    # Calculate risk levels for all locations
    for loc in Location.objects.filter(is_active=True):
        score, level = predict_for_location(loc)
        kpis['alerts'][level] = kpis['alerts'].get(level, 0) + 1
        if level in ['Orange', 'Red']:
            kpis['high_risk_locations'] += 1
    
    kpis['alerts_total'] = sum(kpis['alerts'].values())
    
    # Check for offline sensors (no data in last 24 hours)
    yesterday = timezone.now() - timedelta(hours=24)
    kpis['sensor_offline'] = Location.objects.filter(
        is_active=True,
        sensor_readings__isnull=False
    ).exclude(
        sensor_readings__ts__gte=yesterday
    ).distinct().count()

    # Enhanced chart data - Last 7 days (reduced for performance)
    labels, values, sensor_values = [], [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime('%d %b'))
        values.append(HealthReport.objects.filter(date=d).aggregate(total_cases=Sum('new_cases'))['total_cases'] or 0)
        sensor_values.append(SensorReading.objects.filter(ts__date=d).count())

    # Recent activity
    recent_reports = HealthReport.objects.select_related('location', 'reporter').order_by('-date', '-id')[:10]
    recent_sensors = SensorReading.objects.select_related('location').order_by('-ts', '-id')[:10]
    
    # Top symptom clusters
    top_symptoms = (HealthReport.objects.values('symptom_cluster')
                   .annotate(count=Count('id'), total_cases=Sum('new_cases'))
                   .order_by('-total_cases')[:5])
    
    # Location risk summary (optimized - limit to 5 for performance)
    location_risks = []
    for loc in Location.objects.filter(is_active=True)[:5]:
        score, level = predict_for_location(loc)
        recent_cases = loc.recent_cases_count
        location_risks.append({
            'location': loc,
            'risk_level': level,
            'risk_score': round(score, 2),
            'recent_cases': recent_cases
        })
    
    # Sort by risk score
    location_risks.sort(key=lambda x: x['risk_score'], reverse=True)
    
    # Early warning indicators (optimized - limit to 3 locations)
    from ml.predictor import get_early_warning_indicators
    warning_indicators = []
    for loc in Location.objects.filter(is_active=True)[:3]:
        indicators = get_early_warning_indicators(loc)
        for indicator in indicators:
            if indicator['severity'] in ['HIGH', 'CRITICAL']:
                warning_indicators.append({
                    'location': loc,
                    'indicator': indicator
                })
    
    ctx = {
        'kpis': kpis,
        'chart_labels': labels,
        'chart_values': values,
        'sensor_values': sensor_values,
        'recent_reports': recent_reports,
        'recent_sensors': recent_sensors,
        'top_symptoms': top_symptoms,
        'location_risks': location_risks,
        'warning_indicators': warning_indicators,
    }
    return render(request, 'dashboard.html', ctx)

@role_required('HEALTH_MINISTER')
def minister_dashboard(request):
    today = timezone.localdate()
    kpis = {
        'total_locations': Location.objects.count(),
        'today_reports': HealthReport.objects.filter(date=today).count(),
        'today_sensors': SensorReading.objects.filter(ts__date=today).count(),
    }
    # Disease summary
    from django.db.models import Count
    top_clusters = (HealthReport.objects.values('symptom_cluster')
                    .annotate(count=Count('id'))
                    .order_by('-count')[:5])
    # Trend
    from datetime import timedelta
    labels, values = [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        labels.append(d.strftime('%d %b'))
        values.append(HealthReport.objects.filter(date=d).aggregate(total_cases=Sum('new_cases'))['total_cases'] or 0)
    ctx = {'kpis': kpis, 'chart_labels': labels, 'chart_values': values, 'top_clusters': top_clusters}
    return render(request, 'minister/dashboard.html', ctx)

@role_required('ASHA','CLINIC')
def user_map(request):
    recent_reports = HealthReport.objects.select_related('location').order_by('-date','-id')[:10]
    recent_sensors = SensorReading.objects.select_related('location').order_by('-ts','-id')[:10]
    return render(request, 'user/map.html', {'recent_reports': recent_reports, 'recent_sensors': recent_sensors})

def node_tester(request):
    default_url = getattr(settings, 'NODE_API_URL', '')
    result_json = None
    if request.method == 'POST':
        from django.urls import reverse
        import requests
        url = request.POST.get('url') or default_url
        try:
            resp = requests.post(request.build_absolute_uri(reverse('fetch-node')), json={'url': url}, timeout=10)
            result_json = resp.json()
        except Exception as exc:
            messages.error(request, f"Node fetch failed: {exc}")
    return render(request, 'node_tester.html', {'default_url': default_url, 'result_json': result_json})
