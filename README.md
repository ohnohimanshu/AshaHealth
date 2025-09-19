# 🏥 Smart Health Surveillance & Early Warning System

A comprehensive Django-based web application for monitoring water-borne diseases and providing early warning alerts for public health officials, ASHA workers, and clinics across India.

## 🌟 Features

### 🔐 Role-Based Access Control
- **ASHA Workers**: Upload health reports, view local data
- **Clinics**: Submit health data, access regional analytics
- **Health Ministers**: Executive dashboard, system-wide analytics

### 📊 Real-time Monitoring
- Water quality sensor data collection
- Health report submission and tracking
- AI-powered risk assessment and predictions
- Interactive disease hotspot mapping

### 🤖 AI/ML Capabilities
- Enhanced risk prediction algorithms
- Early warning indicator generation
- Water quality analysis
- Disease outbreak prediction

### 🗺️ Geographic Visualization
- Interactive Leaflet heatmaps
- Real-time disease risk visualization
- Location-based data filtering
- Mobile-responsive map interface

### 📱 Professional UI/UX
- Modern, animated interface with Tailwind CSS + DaisyUI
- Progressive enhancement with HTMX
- Alpine.js for interactive components
- Chart.js for data visualization

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Django 5.0+
- SQLite (included)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd asha_health_app
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create sample data**
   ```bash
   python manage.py populate_sample_data
   ```

6. **Start development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Open http://127.0.0.1:8000 in your browser
   - Login with sample credentials (see below)

## 👥 Sample User Accounts

| Username | Role | Password | Access Level |
|----------|------|----------|--------------|
| asha1 | ASHA Worker | test123 | Upload health reports, view local data |
| asha2 | ASHA Worker | test123 | Upload health reports, view local data |
| clinic1 | Clinic | test123 | Submit health data, regional analytics |
| clinic2 | Clinic | test123 | Submit health data, regional analytics |
| minister | Health Minister | test123 | Executive dashboard, system analytics |

## 🏗️ System Architecture

### Apps Structure
- **`accounts/`**: User authentication and role management
- **`core/`**: Core models (Location, management commands)
- **`ingest/`**: Data ingestion (HealthReport, SensorReading, Alert)
- **`ml/`**: Machine learning predictions and analysis
- **`webapp/`**: Main application views and forms

### Key Models

#### Location
- Geographic locations with coordinates
- Population and infrastructure data
- Risk level calculations
- Hierarchical location structure

#### HealthReport
- Disease case reporting
- Symptom cluster classification
- Age band and severity tracking
- Metadata for supplies and facilities

#### SensorReading
- Water quality parameters (pH, turbidity, chlorine, etc.)
- Environmental conditions
- Device status and battery levels
- Raw sensor data storage

#### Alert
- System-generated warnings
- Risk level notifications
- Location-specific alerts
- Alert management and resolution

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
NODE_API_URL=http://localhost:4000/api/data
TIME_ZONE=Asia/Kolkata
```

### Settings
- **Password Validation**: Disabled for development (simple passwords allowed)
- **Session Management**: 24-hour sessions
- **Email Backend**: Console backend for development
- **Database**: SQLite (production-ready for small to medium deployments)

## 📊 API Endpoints

### Data Ingestion
- `POST /api/sensors/telemetry/` - Submit sensor data
- `POST /api/health/reports/` - Submit health reports
- `GET /api/health/reports/` - Retrieve health reports

### Analytics & Visualization
- `GET /api/heatmap/` - Get heatmap data for disease visualization
- `POST /api/fetch-node/` - Fetch external node data

## 🎨 UI Components

### Dashboard Features
- **KPI Cards**: Real-time statistics and metrics
- **Interactive Charts**: Disease trends and sensor activity
- **Risk Distribution**: Visual risk level breakdown
- **Location Summary**: High-risk area identification
- **Early Warning Indicators**: Proactive alert system

### Forms
- **Health Report Upload**: Comprehensive disease reporting
- **Sensor Data Upload**: Water quality parameter entry
- **User Registration**: Role-based account creation

### Maps
- **Disease Hotspot Map**: Interactive risk visualization
- **Layer Controls**: Toggle between different data views
- **Risk Filtering**: Filter by risk levels
- **Location Popups**: Detailed location information

## 🤖 AI/ML Features

### Risk Prediction Algorithm
- **Water Quality Assessment** (40% weight)
  - pH analysis (optimal: 6.5-8.5)
  - Turbidity monitoring (lower is better)
  - Chlorine residual (0.2-2.0 mg/L optimal)
  - Electrical conductivity analysis

- **Health Indicators** (35% weight)
  - Case count analysis
  - Severity consideration
  - Age band vulnerability
  - Exponential growth detection

- **Environmental Factors** (15% weight)
  - Temperature impact
  - Seasonal adjustments (monsoon risk)
  - Weather conditions

- **Sensor Reliability** (10% weight)
  - Battery level monitoring
  - Data availability assessment
  - Device status tracking

### Early Warning System
- Case spike detection
- Water quality degradation alerts
- Sensor maintenance notifications
- Risk level escalation

## 📱 Mobile Responsiveness

The application is fully responsive and optimized for:
- Desktop computers
- Tablets
- Mobile phones
- Various screen sizes and orientations

## 🔒 Security Features

- Role-based access control
- CSRF protection
- Secure session management
- Input validation and sanitization
- SQL injection prevention

## 🚀 Deployment

### Production Considerations
1. **Database**: Consider PostgreSQL for production
2. **Static Files**: Configure proper static file serving
3. **Environment**: Set `DEBUG=False` and configure `ALLOWED_HOSTS`
4. **SSL**: Enable HTTPS for secure data transmission
5. **Monitoring**: Implement logging and error tracking

### Scaling Options
- Horizontal scaling with load balancers
- Database replication for high availability
- CDN for static file delivery
- Caching with Redis for improved performance

## 🧪 Testing

### Sample Data
The system includes comprehensive sample data:
- 6 sample locations across different regions
- 5 user accounts with different roles
- 50 health reports with realistic data
- 100 sensor readings with varied parameters
- 10 system alerts for testing

### Test Scenarios
1. **ASHA Worker Flow**: Login → Upload Health Report → View Dashboard
2. **Clinic Flow**: Login → Submit Sensor Data → View Analytics
3. **Minister Flow**: Login → View Executive Dashboard → Export Reports
4. **Map Visualization**: View Disease Map → Filter by Risk Level → Check Alerts

## 📈 Future Enhancements

### Planned Features
- **Mobile App**: Native mobile application
- **SMS Alerts**: Text message notifications
- **Advanced ML**: Deep learning models
- **Integration**: External health system APIs
- **Reporting**: Advanced analytics and reporting
- **Multi-language**: Support for regional languages

### Technical Improvements
- **Real-time Updates**: WebSocket integration
- **Offline Support**: Progressive Web App features
- **Data Export**: PDF/Excel report generation
- **API Documentation**: Swagger/OpenAPI specs
- **Performance**: Query optimization and caching

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🙏 Acknowledgments

- Django framework and community
- Tailwind CSS and DaisyUI
- Leaflet mapping library
- Chart.js for data visualization
- All contributors and testers

---

**Built with ❤️ for public health surveillance in India**