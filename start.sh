#!/bin/bash
# Wildlife Detection System - Linux/Mac Startup Script

echo "============================================================"
echo " WILDLIFE DETECTION SYSTEM - STARTUP"
echo "============================================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found!"
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies if needed
if [ ! -d "venv/lib/python*/site-packages/ultralytics" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

# Download model if not exists
if [ ! -f "models/yolov8n.pt" ]; then
    echo "Downloading YOLOv8 model..."
    python models/download_model.py yolov8n.pt
    echo ""
fi

# Initialize database
if [ ! -f "instance/wildlife_detection.db" ]; then
    echo "Initializing database..."
    python database/init_db.py --sample 20
    echo ""
fi

# Validate configuration
echo "Validating configuration..."
python -c "from config import Config; warnings = Config.validate(); print('\n'.join(warnings)) if warnings else print('Configuration OK')"
echo ""

echo "============================================================"
echo " STARTING APPLICATION"
echo "============================================================"
echo ""
echo "Dashboard URL: http://localhost:5000"
echo "Press Ctrl+C to stop the application"
echo ""

# Start Flask application
python app.py
