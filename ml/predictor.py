# Smart Health Surveillance & Early Warning System Predictor
# Enhanced ML model for water-borne disease risk prediction
import math
from datetime import datetime, timedelta
from django.utils import timezone

def predict_from_features(pH=None, turbidity=None, chlorine=None, new_cases=None, 
                         temp=None, EC=None, battery=None, severity=None, age_band=None):
    """
    Enhanced risk prediction algorithm for water-borne diseases
    Returns risk score in [0,1] and risk level
    """
    score = 0.0
    weights = {
        'water_quality': 0.4,
        'health_indicators': 0.35,
        'environmental': 0.15,
        'sensor_reliability': 0.1
    }
    
    # Water Quality Assessment (40% weight)
    water_quality_score = 0.0
    
    # pH analysis (optimal range 6.5-8.5)
    if pH is not None:
        if 6.5 <= pH <= 8.5:
            water_quality_score += 0.1  # Good pH
        elif 6.0 <= pH < 6.5 or 8.5 < pH <= 9.0:
            water_quality_score += 0.3  # Moderate risk
        else:
            water_quality_score += 0.5  # High risk
    
    # Turbidity analysis (NTU - lower is better)
    if turbidity is not None:
        if turbidity <= 1.0:
            water_quality_score += 0.1  # Excellent
        elif turbidity <= 5.0:
            water_quality_score += 0.2  # Good
        elif turbidity <= 10.0:
            water_quality_score += 0.4  # Moderate
        else:
            water_quality_score += 0.6  # Poor
    
    # Chlorine residual (should be 0.2-2.0 mg/L)
    if chlorine is not None:
        if 0.2 <= chlorine <= 2.0:
            water_quality_score += 0.1  # Adequate disinfection
        elif chlorine < 0.2:
            water_quality_score += 0.4  # Insufficient disinfection
        else:
            water_quality_score += 0.2  # Over-chlorination
    
    # Electrical Conductivity (indicates dissolved solids)
    if EC is not None:
        if EC <= 500:  # Good
            water_quality_score += 0.1
        elif EC <= 1000:  # Moderate
            water_quality_score += 0.2
        else:  # High dissolved solids
            water_quality_score += 0.3
    
    score += min(1.0, water_quality_score) * weights['water_quality']
    
    # Health Indicators (35% weight)
    health_score = 0.0
    if new_cases is not None:
        # Exponential growth consideration
        if new_cases == 0:
            health_score += 0.0
        elif new_cases <= 2:
            health_score += 0.2
        elif new_cases <= 5:
            health_score += 0.4
        elif new_cases <= 10:
            health_score += 0.6
        else:
            health_score += 0.8
    
    # Severity consideration
    if severity:
        severity_multiplier = {
            'MILD': 0.5,
            'MODERATE': 0.7,
            'SEVERE': 1.0
        }.get(severity, 0.5)
        health_score *= severity_multiplier
    
    # Age band vulnerability
    if age_band:
        age_vulnerability = {
            '0-5': 1.2,      # Most vulnerable
            '6-18': 0.8,
            '19-60': 0.6,
            '60+': 1.0,      # High vulnerability
            'ALL': 0.8
        }.get(age_band, 0.8)
        health_score *= age_vulnerability
    
    score += min(1.0, health_score) * weights['health_indicators']
    
    # Environmental Factors (15% weight)
    env_score = 0.0
    if temp is not None:
        # Higher temperatures increase bacterial growth
        if temp > 30:
            env_score += 0.3
        elif temp > 25:
            env_score += 0.2
        elif temp < 10:
            env_score += 0.1  # Very cold water
    
    # Seasonal adjustment (monsoon season increases risk)
    now = timezone.now()
    if 6 <= now.month <= 9:  # Monsoon months
        env_score += 0.2
    
    score += min(1.0, env_score) * weights['environmental']
    
    # Sensor Reliability (10% weight)
    reliability_score = 0.0
    if battery is not None:
        if battery < 20:
            reliability_score += 0.3  # Low battery affects accuracy
        elif battery < 50:
            reliability_score += 0.1
    
    # If no recent data, increase uncertainty
    if pH is None and turbidity is None and chlorine is None:
        reliability_score += 0.5  # High uncertainty without data
    
    score += min(1.0, reliability_score) * weights['sensor_reliability']
    
    # Final score normalization
    score = max(0.0, min(1.0, score))
    
    # Risk level classification
    if score < 0.2:
        level = 'Green'
    elif score < 0.4:
        level = 'Yellow'
    elif score < 0.7:
        level = 'Orange'
    else:
        level = 'Red'
    
    return score, level

def map_score_to_intensity(score: float):
    """Map risk score to heat map intensity and color"""
    score = max(0.0, min(1.0, float(score or 0.0)))
    if score < 0.2:
        return score * 0.3, 'Green'  # Low intensity for green
    elif score < 0.4:
        return score * 0.6, 'Yellow'
    elif score < 0.7:
        return score * 0.8, 'Orange'
    else:
        return score, 'Red'  # Full intensity for red

def predict_for_location(location):
    """Enhanced prediction for a location with trend analysis"""
    try:
        # Get latest sensor reading
        latest_sensor = location.sensor_readings.order_by('-ts').first()
    except Exception:
        latest_sensor = None
    
    try:
        # Get latest health report
        latest_report = location.health_reports.order_by('-date', '-id').first()
    except Exception:
        latest_report = None
    
    # Extract features
    pH = getattr(latest_sensor, 'pH', None) if latest_sensor else None
    turbidity = getattr(latest_sensor, 'turbidity', None) if latest_sensor else None
    chlorine = getattr(latest_sensor, 'chlorine', None) if latest_sensor else None
    temp = getattr(latest_sensor, 'temp', None) if latest_sensor else None
    EC = getattr(latest_sensor, 'EC', None) if latest_sensor else None
    battery = getattr(latest_sensor, 'battery', None) if latest_sensor else None
    
    new_cases = getattr(latest_report, 'new_cases', None) if latest_report else None
    severity = getattr(latest_report, 'severity', None) if latest_report else None
    age_band = getattr(latest_report, 'age_band', None) if latest_report else None
    
    # Calculate base prediction
    score, level = predict_from_features(
        pH=pH, turbidity=turbidity, chlorine=chlorine, new_cases=new_cases,
        temp=temp, EC=EC, battery=battery, severity=severity, age_band=age_band
    )
    
    return score, level

def get_early_warning_indicators(location):
    """Generate early warning indicators for a location"""
    from django.db import models
    indicators = []
    
    try:
        # Check for recent spike in cases
        week_ago = timezone.now().date() - timedelta(days=7)
        recent_cases = location.health_reports.filter(date__gte=week_ago).aggregate(
            total=models.Sum('new_cases')
        )['total'] or 0
        
        if recent_cases > 5:
            indicators.append({
                'type': 'CASE_SPIKE',
                'severity': 'HIGH' if recent_cases > 10 else 'MEDIUM',
                'message': f'Recent spike: {recent_cases} cases in last 7 days'
            })
        
        # Check water quality degradation
        latest_sensor = location.sensor_readings.order_by('-ts').first()
        if latest_sensor:
            if latest_sensor.turbidity and latest_sensor.turbidity > 10:
                indicators.append({
                    'type': 'WATER_QUALITY',
                    'severity': 'HIGH',
                    'message': f'High turbidity: {latest_sensor.turbidity} NTU'
                })
            
            if latest_sensor.chlorine and latest_sensor.chlorine < 0.2:
                indicators.append({
                    'type': 'WATER_QUALITY',
                    'severity': 'MEDIUM',
                    'message': 'Insufficient chlorine residual'
                })
        
        # Check sensor battery
        if latest_sensor and latest_sensor.battery and latest_sensor.battery < 20:
            indicators.append({
                'type': 'SENSOR_MAINTENANCE',
                'severity': 'LOW',
                'message': f'Low sensor battery: {latest_sensor.battery}%'
            })
            
    except Exception as e:
        indicators.append({
            'type': 'SYSTEM_ERROR',
            'severity': 'LOW',
            'message': f'Error analyzing indicators: {str(e)}'
        })
    
    return indicators
