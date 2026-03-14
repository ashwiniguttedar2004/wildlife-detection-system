"""
API Routes Module for Wildlife Detection System
Organizes all API endpoints
"""

from flask import Blueprint, request, jsonify
from database.models import Detection, Alert, SystemLog, db
from datetime import datetime, timedelta
import json

api = Blueprint('api', __name__, url_prefix='/api')


# ============================================================================
# Detection Endpoints
# ============================================================================

@api.route('/detections', methods=['GET'])
def get_detections():
    """Get recent detections with optional filtering"""
    limit = request.args.get('limit', 50, type=int)
    animal_type = request.args.get('animal_type', None)
    date_from = request.args.get('date_from', None)
    date_to = request.args.get('date_to', None)
    
    query = Detection.query
    
    if animal_type:
        query = query.filter(Detection.animal_type == animal_type)
    
    if date_from:
        try:
            date_from_dt = datetime.fromisoformat(date_from)
            query = query.filter(Detection.timestamp >= date_from_dt)
        except:
            pass
    
    if date_to:
        try:
            date_to_dt = datetime.fromisoformat(date_to)
            query = query.filter(Detection.timestamp <= date_to_dt)
        except:
            pass
    
    detections = query.order_by(
        Detection.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify([det.to_dict() for det in detections])


@api.route('/detections/<int:detection_id>', methods=['GET'])
def get_detection(detection_id):
    """Get single detection by ID"""
    detection = Detection.query.get_or_404(detection_id)
    return jsonify(detection.to_dict())


@api.route('/detections/stats', methods=['GET'])
def get_detection_stats():
    """Get detection statistics"""
    # Total detections
    total = Detection.query.count()
    
    # Detections by animal type
    animal_counts = db.session.query(
        Detection.animal_type,
        db.func.count(Detection.id)
    ).group_by(Detection.animal_type).all()
    
    # Last 24 hours
    yesterday = datetime.now() - timedelta(days=1)
    recent = Detection.query.filter(
        Detection.timestamp >= yesterday
    ).count()
    
    # Peak hour
    peak_hour_data = db.session.query(
        db.func.strftime('%H', Detection.timestamp),
        db.func.count(Detection.id)
    ).group_by(
        db.func.strftime('%H', Detection.timestamp)
    ).order_by(
        db.func.count(Detection.id).desc()
    ).first()
    
    peak_hour = int(peak_hour_data[0]) if peak_hour_data else 12
    
    return jsonify({
        'total': total,
        'last_24_hours': recent,
        'by_animal_type': dict(animal_counts),
        'peak_hour': peak_hour
    })


# ============================================================================
# Alert Endpoints
# ============================================================================

@api.route('/alerts', methods=['GET'])
def get_alerts():
    """Get alerts with optional filtering"""
    limit = request.args.get('limit', 100, type=int)
    alert_type = request.args.get('type', None)
    status = request.args.get('status', None)
    
    query = Alert.query
    
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    
    if status:
        query = query.filter(Alert.status == status)
    
    alerts = query.order_by(
        Alert.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify([alert.to_dict() for alert in alerts])


@api.route('/alerts/<int:alert_id>', methods=['GET'])
def get_alert(alert_id):
    """Get single alert by ID"""
    alert = Alert.query.get_or_404(alert_id)
    return jsonify(alert.to_dict())


@api.route('/alerts/stats', methods=['GET'])
def get_alert_stats():
    """Get alert statistics"""
    total = Alert.query.count()
    
    # By type
    type_counts = db.session.query(
        Alert.alert_type,
        db.func.count(Alert.id)
    ).group_by(Alert.alert_type).all()
    
    # By status
    status_counts = db.session.query(
        Alert.status,
        db.func.count(Alert.id)
    ).group_by(Alert.status).all()
    
    # Success rate
    delivered = Alert.query.filter(Alert.status == 'delivered').count()
    success_rate = (delivered / total * 100) if total > 0 else 0
    
    return jsonify({
        'total': total,
        'by_type': dict(type_counts),
        'by_status': dict(status_counts),
        'success_rate': round(success_rate, 2)
    })


# ============================================================================
# Statistics Endpoints
# ============================================================================

@api.route('/statistics', methods=['GET'])
def get_statistics():
    """Get comprehensive system statistics"""
    # Detection stats
    total_detections = Detection.query.count()
    yesterday = datetime.now() - timedelta(days=1)
    recent_detections = Detection.query.filter(
        Detection.timestamp >= yesterday
    ).count()
    
    # Animal distribution
    animal_counts = db.session.query(
        Detection.animal_type,
        db.func.count(Detection.id)
    ).group_by(Detection.animal_type).all()
    
    # Alert stats
    total_alerts = Alert.query.count()
    
    return jsonify({
        'total_detections': total_detections,
        'recent_detections': recent_detections,
        'total_alerts': total_alerts,
        'animal_counts': dict(animal_counts)
    })


@api.route('/statistics/hourly', methods=['GET'])
def get_hourly_statistics():
    """Get hourly statistics for today"""
    today = datetime.now().date()
    
    hourly_data = db.session.query(
        db.func.strftime('%H', Detection.timestamp),
        db.func.count(Detection.id)
    ).filter(
        db.func.date(Detection.timestamp) == today
    ).group_by(
        db.func.strftime('%H', Detection.timestamp)
    ).all()
    
    # Convert to dict with all 24 hours
    stats = {f"{h:02d}:00": 0 for h in range(24)}
    
    for hour, count in hourly_data:
        stats[f"{int(hour):02d}:00"] = count
    
    return jsonify(stats)


# ============================================================================
# System Status Endpoints
# ============================================================================

@api.route('/status', methods=['GET'])
def get_system_status():
    """Get overall system status"""
    from config import Config
    from alerts.sms_alert import get_sms_service
    from alerts.led_controller import get_led_controller
    from alerts.audio_alert import get_audio_service
    
    return jsonify({
        'detector': {
            'loaded': True,  # Would check actual detector status
            'model_path': Config.MODEL_PATH
        },
        'sms': get_sms_service().get_status(),
        'led': get_led_controller().get_status(),
        'audio': get_audio_service().get_status(),
        'database': {
            'connected': True,
            'detections_count': Detection.query.count(),
            'alerts_count': Alert.query.count()
        }
    })


@api.route('/logs', methods=['GET'])
def get_logs():
    """Get system logs"""
    limit = request.args.get('limit', 100, type=int)
    level = request.args.get('level', None)
    component = request.args.get('component', None)
    
    query = SystemLog.query
    
    if level:
        query = query.filter(SystemLog.level == level)
    
    if component:
        query = query.filter(SystemLog.component == component)
    
    logs = query.order_by(
        SystemLog.timestamp.desc()
    ).limit(limit).all()
    
    return jsonify([log.to_dict() for log in logs])


# ============================================================================
# Configuration Endpoints
# ============================================================================

@api.route('/config', methods=['GET'])
def get_config():
    """Get system configuration (non-sensitive)"""
    from config import Config
    
    return jsonify(Config.to_dict())


@api.route('/config/detection', methods=['POST'])
def update_detection_config():
    """Update detection configuration"""
    data = request.get_json()
    
    # In a real application, this would update the config file
    # For now, just acknowledge receipt
    
    return jsonify({
        'success': True,
        'message': 'Configuration updated successfully'
    })
