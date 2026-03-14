"""
Main Flask Application for Wildlife Detection System
Provides web dashboard, API endpoints, and real-time monitoring
"""

import os
import sys
from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from datetime import datetime, timedelta
import cv2
import base64
import threading
import time

# Import project modules
from config import Config
from database.models import db, Detection, Alert, SystemLog, CameraConfig, init_database
from models.animal_detector import AnimalDetector
from alerts.sms_alert import get_sms_service
from alerts.led_controller import get_led_controller
from alerts.audio_alert import get_audio_service
from api.routes import api


def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config.from_object(Config)
    
    # Initialize extensions
    CORS(app)
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    # Register blueprints
    app.register_blueprint(api)
    
    # Initialize database
    init_database(app)
    
    # Initialize services
    detector = None
    sms_service = None
    led_controller = None
    audio_service = None
    
    # Store in app context for routes to access
    app.detector = None
    app.services = {}
    
    return app, socketio


# Create app instance
app, socketio = create_app()


# ============================================================================
# WEBSOCKET EVENT HANDLERS
# ============================================================================

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print("Client connected to WebSocket")
    emit('status', {'message': 'Connected to wildlife detection system'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print("Client disconnected from WebSocket")


@socketio.on('start_detection')
def handle_start_detection():
    """Start animal detection stream"""
    if app.detector is None:
        emit('error', {'message': 'Detector not initialized'})
        return
    
    emit('status', {'message': 'Detection started'})


@socketio.on('stop_detection')
def handle_stop_detection():
    """Stop animal detection stream"""
    emit('status', {'message': 'Detection stopped'})


# ============================================================================
# WEB ROUTES
# ============================================================================

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/alerts')
def alerts_page():
    """Alert history page"""
    return render_template('alerts.html')


@app.route('/settings')
def settings_page():
    """Settings page"""
    return render_template('settings.html')


@app.route('/cameras')
def cameras_page():
    """Camera management page"""
    return render_template('cameras.html')


# ============================================================================
# API ENDPOINTS - Detection
# ============================================================================

@app.route('/api/detect/image', methods=['POST'])
def detect_image():
    """Detect animals in uploaded image"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    file = request.files['image']
    
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400
    
    # Save uploaded file
    upload_path = os.path.join(Config.UPLOAD_FOLDER, file.filename)
    file.save(upload_path)
    
    # Run detection
    if app.detector:
        try:
            annotated_frame, detections = app.detector.detect_image(upload_path)
            
            # Save annotated image
            output_path = os.path.join(Config.UPLOAD_FOLDER, f'annotated_{file.filename}')
            cv2.imwrite(output_path, annotated_frame)
            
            return jsonify({
                'success': True,
                'detections': detections,
                'output_image': f'/static/uploads/annotated_{file.filename}'
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    else:
        return jsonify({'error': 'Detector not initialized'}), 500


@app.route('/api/detect/stream')
def detect_stream():
    """Get detection stream status"""
    return jsonify({
        'status': 'running' if app.detector else 'stopped',
        'detector_loaded': app.detector is not None
    })


# ============================================================================
# API ENDPOINTS - Data
# ============================================================================

@app.route('/api/detections')
def get_detections():
    """Get recent detections"""
    limit = request.args.get('limit', 50, type=int)
    detections = Detection.query.order_by(
        Detection.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify([det.to_dict() for det in detections])


@app.route('/api/alerts')
def get_alerts():
    """Get alert history"""
    limit = request.args.get('limit', 100, type=int)
    alerts = Alert.query.order_by(
        Alert.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify([alert.to_dict() for alert in alerts])


@app.route('/api/statistics')
def get_statistics():
    """Get detection statistics"""
    # Get total detections
    total_detections = Detection.query.count()
    
    # Get detections by animal type
    animal_counts = db.session.query(
        Detection.animal_type,
        db.func.count(Detection.id)
    ).group_by(Detection.animal_type).all()
    
    # Get recent activity (last 24 hours)
    yesterday = datetime.now() - timedelta(days=1)
    recent_detections = Detection.query.filter(
        Detection.timestamp >= yesterday
    ).count()
    
    # Get alerts sent
    total_alerts = Alert.query.count()
    
    return jsonify({
        'total_detections': total_detections,
        'recent_detections': recent_detections,
        'total_alerts': total_alerts,
        'animal_counts': dict(animal_counts)
    })


# ============================================================================
# API ENDPOINTS - Services
# ============================================================================

@app.route('/api/services/status')
def get_services_status():
    """Get status of all services"""
    return jsonify({
        'detector': {
            'loaded': app.detector is not None,
            'model_path': Config.MODEL_PATH
        },
        'sms': get_sms_service().get_status(),
        'led': get_led_controller().get_status(),
        'audio': get_audio_service().get_status()
    })


@app.route('/api/services/test/sms', methods=['POST'])
def test_sms_service():
    """Test SMS service"""
    sms = get_sms_service()
    result = sms.test_service()
    return jsonify(result)


@app.route('/api/services/test/audio', methods=['POST'])
def test_audio_service():
    """Test audio service"""
    audio = get_audio_service()
    success = audio.test_audio()
    return jsonify({'success': success})


# ============================================================================
# VIDEO STREAMING
# ============================================================================

def generate_frames():
    """Generate video frames for streaming"""
    camera = cv2.VideoCapture(Config.CAMERA_ID)
    
    while True:
        success, frame = camera.read()
        if not success:
            break
        
        # Add timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(
            frame,
            timestamp,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )
        
        # Encode frame
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    
    camera.release()


@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# ============================================================================
# INITIALIZATION
# ============================================================================

def initialize_services():
    """Initialize all system services"""
    print("\n" + "=" * 60)
    print("INITIALIZING WILDLIFE DETECTION SYSTEM")
    print("=" * 60)
    
    # Initialize detector
    print("\n[1/4] Loading AI model...")
    try:
        from models.animal_detector import AnimalDetector
        app.detector = AnimalDetector(
            model_path=Config.MODEL_PATH,
            confidence_threshold=Config.CONFIDENCE_THRESHOLD
        )
        print(f"✓ Detector loaded: {Config.MODEL_PATH}")
    except Exception as e:
        print(f"✗ Failed to load detector: {e}")
        app.detector = None
    
    # Initialize alert services
    print("\n[2/4] Initializing SMS alert service...")
    sms_service = get_sms_service()
    
    print("\n[3/4] Initializing LED controller...")
    led_ctrl = get_led_controller(simulated=True)
    
    print("\n[4/4] Initializing audio alert service...")
    audio_srv = get_audio_service()
    
    # Validate configuration
    print("\n" + "-" * 60)
    warnings = Config.validate()
    if warnings:
        print("⚠ CONFIGURATION WARNINGS:")
        for warning in warnings:
            print(f"  - {warning}")
    else:
        print("✓ Configuration validated")
    
    print("\n" + "=" * 60)
    print("SYSTEM READY")
    print("=" * 60)
    print(f"\nDashboard URL: http://{Config.DASHBOARD_HOST}:{Config.DASHBOARD_PORT}")
    print("Press Ctrl+C to exit\n")


if __name__ == '__main__':
    # Initialize services
    initialize_services()
    
    # Ensure upload folder exists
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    
    # Run application
    socketio.run(
        app,
        host=Config.DASHBOARD_HOST,
        port=Config.DASHBOARD_PORT,
        debug=Config.DEBUG
    )
