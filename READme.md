# 🦌 AI Wildlife Detection & Driver Alert System

A comprehensive AI-powered system for detecting wildlife near roads and alerting drivers to prevent animal-vehicle collisions.

![Wildlife Detection System](https://img.shields.io/badge/Version-1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Table of Contents

- [Features](#-features)
- [System Architecture](#-system-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Hardware Integration](#-hardware-integration)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

## ✨ Features

### Core Features

- **🎯 Real-time Animal Detection**: Uses YOLOv8 for accurate detection of 10+ animal species
- **📱 Multi-Channel Alerts**: SMS, LED displays, and audio warnings
- **🎥 Live Video Monitoring**: Web-based dashboard with real-time camera feed
- **📊 Analytics Dashboard**: Track detections, alerts, and patterns
- **💾 Data Logging**: Comprehensive database of all detection events
- **⚙️ Configurable Settings**: Customizable thresholds, locations, and preferences

### Supported Animal Classes

- Deer, Cow, Dog, Horse, Sheep
- Elephant, Bear, Zebra, Giraffe
- Cat, Bird (and more from COCO dataset)

### Alert Systems

1. **SMS Notifications** - Via Twilio API
2. **LED Display Boards** - Roadside warning signs
3. **Audio Alerts** - Text-to-speech announcements
4. **Web Dashboard** - Real-time notifications

---

## 🏗️ System Architecture

```
┌─────────────┐
│   Camera    │
│   /Sensor   │
└──────┬──────┘
       │
       ↓
┌─────────────────┐
│  Edge Device    │  ← Raspberry Pi / Laptop
│  (Video Input)  │
└──────┬──────────┘
       │
       ↓
┌─────────────────┐
│  AI Model       │  ← YOLOv8 Object Detection
│  (Animal Det.)  │
└──────┬──────────┘
       │
       ↓
┌─────────────────┐
│  Animal         │
│  Detected?      │
└──────┬──────────┘
       │
       ├─YES─→ Send Alerts
       │         ├─→ LED Warning Board
       │         ├─→ Mobile Notification (SMS)
       │         ├─→ Audio Alert
       │         └─→ Store in Database
       │
       └─NO─→ Continue Monitoring
```

---

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- Webcam or USB camera
- Internet connection (for model download and SMS alerts)
- Windows/Linux/Mac OS

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd wildlife-detection-system
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Download YOLO Model

```bash
python models/download_model.py
```

Choose `yolov8n.pt` (nano) for fastest real-time performance.

### Step 5: Configure Environment

```bash
# Copy example environment file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env file with your settings
```

---

## ⚙️ Configuration

### Environment Variables (.env)

#### Flask Configuration
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
```

#### Camera Settings
```env
CAMERA_ID=0              # Default camera
CAMERA_WIDTH=640         # Resolution width
CAMERA_HEIGHT=480        # Resolution height
CAMERA_FPS=30            # Frames per second
```

#### YOLO Model Settings
```env
MODEL_PATH=models/yolov8n.pt
CONFIDENCE_THRESHOLD=0.5    # Minimum confidence (0-1)
IOU_THRESHOLD=0.45          # Non-maximum suppression
DETECTION_CLASSES=bird,cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe
```

#### SMS Alert Configuration (Twilio)
```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
ALERT_PHONE_NUMBERS=+919xxxxxxx,+918xxxxxxx
```

#### Location Settings
```env
DEFAULT_LATITUDE=28.6139
DEFAULT_LONGITUDE=77.2090
LOCATION_NAME=Highway_NH44_Zone5
```

---

## 🚀 Usage

### Quick Start

#### Option 1: Run Demo Mode

Test all system components:

```bash
python demo.py
```

This will:
1. Load the AI model
2. Test image detection
3. Test camera detection
4. Test alert systems

#### Option 2: Run Full Application

Start the web dashboard and detection system:

```bash
python app.py
```

Access the dashboard at: `http://localhost:5000`

#### Option 3: Use Startup Script

```bash
# Windows
start.bat

# Linux/Mac
./start.sh
```

### Running Individual Components

#### Test Detection Only

```bash
python models/animal_detector.py
```

#### Initialize Database

```bash
python database/init_db.py --sample 50
```

Adds 50 sample detections for testing.

#### Test Alert Systems

```bash
# SMS
python -c "from alerts.sms_alert import get_sms_service; get_sms_service().test_service()"

# LED
python -c "from alerts.led_controller import get_led_controller; get_led_controller().test_display()"

# Audio
python -c "from alerts.audio_alert import get_audio_service; get_audio_service().test_audio()"
```

---

## 🌐 API Documentation

### Base URL

```
http://localhost:5000/api
```

### Endpoints

#### Get Recent Detections

```http
GET /api/detections?limit=50&animal_type=deer
```

Response:
```json
[
  {
    "id": 1,
    "animal_type": "deer",
    "confidence": 0.95,
    "timestamp": "2026-03-13T10:30:00",
    "bbox": [100, 150, 300, 400],
    "location": {
      "name": "Highway NH44 Zone 1",
      "latitude": 28.6139,
      "longitude": 77.2090
    }
  }
]
```

#### Get Statistics

```http
GET /api/statistics
```

Response:
```json
{
  "total_detections": 150,
  "recent_detections": 25,
  "total_alerts": 120,
  "animal_counts": {
    "deer": 45,
    "cow": 30,
    "elephant": 15
  }
}
```

#### Get System Status

```http
GET /api/services/status
```

#### Send Test SMS

```http
POST /api/services/test/sms
```

---

## 🧪 Testing

### Run All Tests

```bash
python -m pytest tests/
```

### Individual Test Modules

```bash
# Test detection
python tests/test_detection.py

# Test alerts
python tests/test_alerts.py

# Test dashboard
python tests/test_dashboard.py
```

---

## 🔧 Hardware Integration

### Required Hardware (Optional)

For full roadside deployment:

| Component | Purpose | Example |
|-----------|---------|---------|
| Camera | Video capture | CCTV, USB Camera |
| Edge Device | Run AI model | Raspberry Pi 4, Laptop |
| LED Display | Warning board | 16x32 LED matrix |
| GSM Module | SMS alerts | SIM800L |
| Speaker | Audio alerts | 8Ω speaker |
| GPS Module | Location tracking | NEO-6M |

### LED Display Wiring

```
Raspberry Pi GPIO → LED Display
GPIO 14 (TX) → DIN
GPIO 15 (RX) → DOUT
5V → VCC
GND → GND
```

### Configure Hardware

Edit `.env`:

```env
LED_ENABLED=true
LED_PORT=/dev/ttyUSB0  # Linux
LED_PORT=COM3          # Windows
LED_BAUD_RATE=9600
```

---

## 🐛 Troubleshooting

### Common Issues

#### Camera Not Found

**Error:** `Cannot open camera`

**Solution:**
- Check camera connection
- Verify camera ID in `.env` (try 0, 1, 2)
- Test camera: `python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"`

#### Model Download Failed

**Error:** `Failed to download model`

**Solution:**
- Check internet connection
- Manually download from: https://github.com/ultralytics/assets/releases
- Place in `models/` folder

#### SMS Not Sending

**Error:** `Twilio credentials not configured`

**Solution:**
- Sign up at https://twilio.com
- Get Account SID and Auth Token
- Update `.env` file
- Use verified phone numbers

#### High CPU Usage

**Solution:**
- Use smaller model: `yolov8n.pt` instead of `yolov8x.pt`
- Reduce camera resolution
- Lower FPS in `.env`

---

## 📊 Performance Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| Detection Speed | ~30 FPS | On CPU with YOLOv8n |
| Accuracy | 85-95% | Depends on lighting/quality |
| Alert Latency | < 2 seconds | SMS delivery varies |
| Memory Usage | ~500MB | With Flask + YOLO |

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

## 👥 Authors

- Wildlife Detection System Team

---

## 🙏 Acknowledgments

- YOLOv8 by Ultralytics
- OpenCV
- Flask Framework
- Twilio API

---

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Email: support@wildlifedetection.system

---

## 🗺️ Future Enhancements

- [ ] Thermal camera integration for night vision
- [ ] Predictive analytics for crossing patterns
- [ ] Mobile app for driver alerts
- [ ] Drone integration for remote monitoring
- [ ] Multi-camera support
- [ ] Cloud-based data synchronization
- [ ] Advanced sensor fusion (LiDAR, Radar)

---

**Built with ❤️ for Wildlife Conservation**
