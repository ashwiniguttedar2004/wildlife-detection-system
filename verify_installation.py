"""
Installation Verification Script
Checks if all components are properly installed and configured
"""

import sys
import os
from datetime import datetime

print("=" * 70)
print("WILDLIFE DETECTION SYSTEM - INSTALLATION VERIFICATION")
print("=" * 70)
print(f"\nTimestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# Track overall status
all_passed = True

# ============================================================================
# Test 1: Python Version
# ============================================================================
print("[1/8] Checking Python version...")
python_version = sys.version_info
if python_version.major >= 3 and python_version.minor >= 8:
    print(f"  ✓ Python {python_version.major}.{python_version.minor}.{python_version.micro} - OK")
else:
    print(f"  ✗ Python {python_version.major}.{python_version.minor} - NEEDS 3.8+")
    all_passed = False
print()

# ============================================================================
# Test 2: Required Packages
# ============================================================================
print("[2/8] Checking required packages...")
required_packages = {
    'ultralytics': 'YOLOv8 object detection',
    'cv2': 'OpenCV for video processing',
    'flask': 'Web framework',
    'flask_cors': 'CORS support',
    'flask_sqlalchemy': 'Database ORM',
    'twilio': 'SMS alerts',
    'numpy': 'Numerical operations',
    'PIL': 'Image processing'
}

for package, purpose in required_packages.items():
    try:
        __import__(package)
        print(f"  ✓ {package:20s} - OK ({purpose})")
    except ImportError:
        print(f"  ✗ {package:20s} - MISSING ({purpose})")
        all_passed = False
print()

# ============================================================================
# Test 3: Project Structure
# ============================================================================
print("[3/8] Checking project structure...")
required_dirs = [
    'models',
    'utils',
    'alerts',
    'database',
    'static',
    'templates',
    'api',
    'data'
]

for directory in required_dirs:
    if os.path.isdir(directory):
        print(f"  ✓ {directory:20s} - OK")
    else:
        print(f"  ✗ {directory:20s} - MISSING")
        all_passed = False
print()

# ============================================================================
# Test 4: Core Files
# ============================================================================
print("[4/8] Checking core files...")
required_files = [
    'app.py',
    'config.py',
    'requirements.txt',
    '.env',
    'models/animal_detector.py',
    'utils/video_processor.py',
    'alerts/sms_alert.py',
    'database/models.py',
    'api/routes.py'
]

for filepath in required_files:
    if os.path.isfile(filepath):
        print(f"  ✓ {filepath:30s} - OK")
    else:
        print(f"  ✗ {filepath:30s} - MISSING")
        all_passed = False
print()

# ============================================================================
# Test 5: Configuration
# ============================================================================
print("[5/8] Checking configuration...")
try:
    from config import Config
    
    # Check critical settings
    checks = [
        ('MODEL_PATH', Config.MODEL_PATH),
        ('CAMERA_ID', str(Config.CAMERA_ID)),
        ('DATABASE_URL', Config.SQLALCHEMY_DATABASE_URI),
        ('DASHBOARD_PORT', str(Config.DASHBOARD_PORT))
    ]
    
    for name, value in checks:
        if value:
            print(f"  ✓ {name:20s} - Configured ({value})")
        else:
            print(f"  ✗ {name:20s} - Not configured")
            all_passed = False
    
    # Check Twilio credentials (warning only, not critical)
    if Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN:
        print(f"  ✓ TWILIO credentials   - Configured")
    else:
        print(f"  ⚠ TWILIO credentials   - Not configured (SMS won't work)")
        
except Exception as e:
    print(f"  ✗ Configuration error: {e}")
    all_passed = False
print()

# ============================================================================
# Test 6: Database
# ============================================================================
print("[6/8] Checking database setup...")
try:
    from flask import Flask
    from database.models import db
    
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_verify.db'
    
    db.init_app(app)
    with app.app_context():
        db.create_all()
        print("  ✓ Database initialization - OK")
    
    # Clean up test database
    if os.path.exists('instance/test_verify.db'):
        os.remove('instance/test_verify.db')
    
except Exception as e:
    print(f"  ✗ Database error: {e}")
    all_passed = False
print()

# ============================================================================
# Test 7: Model Availability
# ============================================================================
print("[7/8] Checking YOLO model...")
model_path = 'models/yolov8n.pt'
if os.path.exists(model_path):
    print(f"  ✓ Model found at {model_path}")
    file_size = os.path.getsize(model_path) / (1024 * 1024)
    print(f"    Size: {file_size:.2f} MB")
else:
    print(f"  ⚠ Model not found at {model_path}")
    print("    Run: python models/download_model.py")
print()

# ============================================================================
# Test 8: Camera Access
# ============================================================================
print("[8/8] Checking camera access...")
try:
    import cv2
    
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"  ✓ Camera 0 - Accessible ({frame.shape[1]}x{frame.shape[0]})")
        else:
            print(f"  ⚠ Camera 0 - Opened but failed to read")
        cap.release()
    else:
        print(f"  ⚠ Camera 0 - Not accessible (may need to connect)")
except Exception as e:
    print(f"  ✗ Camera error: {e}")
print()

# ============================================================================
# Summary
# ============================================================================
print("=" * 70)
if all_passed:
    print("✅ ALL CHECKS PASSED!")
    print("\nYour system is ready to run.")
    print("\nNext steps:")
    print("  1. Download YOLO model: python models/download_model.py")
    print("  2. Initialize database: python database/init_db.py --sample 50")
    print("  3. Start application: python app.py")
    print("  4. Open browser: http://localhost:5000")
else:
    print("⚠️  SOME CHECKS FAILED")
    print("\nPlease address the issues above before running the application.")
    print("\nCommon fixes:")
    print("  - Install missing packages: pip install -r requirements.txt")
    print("  - Create .env file: copy .env.example .env")
    print("  - Download model: python models/download_model.py")

print("=" * 70)

# Exit with appropriate code
sys.exit(0 if all_passed else 1)
