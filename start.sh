#!/bin/bash

# Smart Health Surveillance System - Startup Script
echo "🏥 Starting Smart Health Surveillance System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️ Running database migrations..."
python manage.py migrate

# Create sample data
echo "🌱 Creating sample data..."
python manage.py populate_sample_data

# Start development server
echo "🚀 Starting development server..."
echo ""
echo "✅ System is ready!"
echo "🌐 Open http://127.0.0.1:8000 in your browser"
echo ""
echo "👥 Sample user accounts:"
echo "   - asha1 (ASHA Worker) - password: test123"
echo "   - clinic1 (Clinic) - password: test123"
echo "   - minister (Health Minister) - password: test123"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python manage.py runserver
