from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Location
from ingest.models import HealthReport, SensorReading, Alert
from accounts.models import UserProfile
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create sample locations
        locations_data = [
            {'code': 'VIL001', 'name': 'Village Alpha', 'lat': 28.6139, 'lng': 77.2090, 'population': 1500, 'water_source': 'Borewell', 'sanitation_coverage': 85.0},
            {'code': 'VIL002', 'name': 'Village Beta', 'lat': 28.6149, 'lng': 77.2100, 'population': 2000, 'water_source': 'Hand Pump', 'sanitation_coverage': 70.0},
            {'code': 'VIL003', 'name': 'Village Gamma', 'lat': 28.6159, 'lng': 77.2110, 'population': 1200, 'water_source': 'Tube Well', 'sanitation_coverage': 90.0},
            {'code': 'WARD001', 'name': 'Ward 1', 'lat': 28.6169, 'lng': 77.2120, 'population': 5000, 'water_source': 'Municipal Supply', 'sanitation_coverage': 95.0},
            {'code': 'WARD002', 'name': 'Ward 2', 'lat': 28.6179, 'lng': 77.2130, 'population': 4500, 'water_source': 'Municipal Supply', 'sanitation_coverage': 88.0},
            {'code': 'BLOCK001', 'name': 'Block A', 'lat': 28.6189, 'lng': 77.2140, 'population': 15000, 'water_source': 'Multiple Sources', 'sanitation_coverage': 75.0},
        ]
        
        locations = []
        for loc_data in locations_data:
            location, created = Location.objects.get_or_create(
                code=loc_data['code'],
                defaults=loc_data
            )
            locations.append(location)
            if created:
                self.stdout.write(f'Created location: {location.name}')
        
        # Create sample users
        users_data = [
            {'username': 'asha1', 'email': 'asha1@example.com', 'role': 'ASHA'},
            {'username': 'asha2', 'email': 'asha2@example.com', 'role': 'ASHA'},
            {'username': 'clinic1', 'email': 'clinic1@example.com', 'role': 'CLINIC'},
            {'username': 'clinic2', 'email': 'clinic2@example.com', 'role': 'CLINIC'},
            {'username': 'minister', 'email': 'minister@example.com', 'role': 'HEALTH_MINISTER'},
        ]
        
        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'first_name': user_data['username'].title(),
                    'last_name': 'User'
                }
            )
            if created:
                user.set_password('test123')
                user.save()
                
                # Create profile
                UserProfile.objects.get_or_create(
                    user=user,
                    defaults={'role': user_data['role']}
                )
                self.stdout.write(f'Created user: {user.username}')
            users.append(user)
        
        # Create sample health reports
        symptoms = ['DIARRHEA', 'VOMITING', 'FEVER', 'DEHYDRATION', 'SKIN_RASH', 'RESPIRATORY']
        age_bands = ['0-5', '6-18', '19-60', '60+', 'ALL']
        severities = ['MILD', 'MODERATE', 'SEVERE']
        reporter_types = ['ASHA', 'CLINIC']
        
        for i in range(50):
            location = random.choice(locations)
            reporter = random.choice(users)
            date = datetime.now().date() - timedelta(days=random.randint(0, 30))
            
            HealthReport.objects.create(
                location=location,
                reporter=reporter,
                date=date,
                reporter_type=random.choice(reporter_types),
                symptom_cluster=random.choice(symptoms),
                new_cases=random.randint(0, 15),
                age_band=random.choice(age_bands),
                severity=random.choice(severities),
                referrals=random.randint(0, 5),
                facility_id=f'FAC{random.randint(100, 999)}',
                notes=f'Sample health report {i+1}',
                metadata={
                    'ORS_stock_days': random.randint(0, 30),
                    'IV_fluids_stock_days': random.randint(0, 20),
                    'chlorine_tabs_stock_days': random.randint(0, 25)
                }
            )
        
        self.stdout.write('Created 50 health reports')
        
        # Create sample sensor readings
        for i in range(100):
            location = random.choice(locations)
            timestamp = datetime.now() - timedelta(hours=random.randint(0, 168))  # Last week
            
            SensorReading.objects.create(
                location=location,
                ts=timestamp,
                pH=round(random.uniform(6.0, 9.0), 2),
                turbidity=round(random.uniform(0.5, 15.0), 2),
                EC=round(random.uniform(200, 1200), 0),
                temp=round(random.uniform(20, 35), 1),
                chlorine=round(random.uniform(0.1, 3.0), 2),
                battery=round(random.uniform(20, 100), 0),
                raw_json={
                    'device_id': f'DEV{random.randint(1000, 9999)}',
                    'firmware_version': '1.2.3',
                    'signal_strength': random.randint(60, 100)
                }
            )
        
        self.stdout.write('Created 100 sensor readings')
        
        # Create sample alerts
        alert_types = ['WATER_QUALITY', 'DISEASE_OUTBREAK', 'SENSOR_OFFLINE', 'HIGH_RISK']
        alert_severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
        
        for i in range(10):
            location = random.choice(locations)
            alert_type = random.choice(alert_types)
            severity = random.choice(alert_severities)
            
            Alert.objects.create(
                alert_type=alert_type,
                severity=severity,
                location=location,
                title=f'Sample Alert {i+1}',
                description=f'This is a sample {alert_type.lower().replace("_", " ")} alert for {location.name}',
                created_by=random.choice(users)
            )
        
        self.stdout.write('Created 10 alerts')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with sample data!')
        )
        self.stdout.write('Sample users created:')
        self.stdout.write('- asha1 (ASHA Worker) - password: test123')
        self.stdout.write('- asha2 (ASHA Worker) - password: test123')
        self.stdout.write('- clinic1 (Clinic) - password: test123')
        self.stdout.write('- clinic2 (Clinic) - password: test123')
        self.stdout.write('- minister (Health Minister) - password: test123')
