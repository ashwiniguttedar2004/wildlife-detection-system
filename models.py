"""
Database Models for Wildlife Detection System
Stores detection events, alerts, and system logs
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class Detection(db.Model):
    """Animal detection event model"""
    
    __tablename__ = 'detections'
    
    id = db.Column(db.Integer, primary_key=True)
    animal_type = db.Column(db.String(50), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Bounding box coordinates
    bbox_x1 = db.Column(db.Integer)
    bbox_y1 = db.Column(db.Integer)
    bbox_x2 = db.Column(db.Integer)
    bbox_y2 = db.Column(db.Integer)
    
    # Location info
    location_name = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    
    # Frame/image reference
    frame_path = db.Column(db.String(255))
    image_data = db.Column(db.LargeBinary)  # Optional: store image directly
    
    # Metadata
    camera_id = db.Column(db.Integer)
    notes = db.Column(db.Text)
    
    # Relationship to alerts
    alerts = db.relationship('Alert', backref='detection', lazy='dynamic')
    
    def __repr__(self):
        return f'<Detection {self.animal_type} at {self.timestamp}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'animal_type': self.animal_type,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat(),
            'bbox': [self.bbox_x1, self.bbox_y1, self.bbox_x2, self.bbox_y2],
            'location': {
                'name': self.location_name,
                'latitude': self.latitude,
                'longitude': self.longitude
            },
            'camera_id': self.camera_id
        }
    
    @classmethod
    def from_detection_result(cls, detection: dict, location: dict = None):
        """
        Create Detection instance from detection result
        
        Args:
            detection: Detection dictionary from AnimalDetector
            location: Location information dictionary
        """
        x1, y1, x2, y2 = detection.get('bbox', [0, 0, 0, 0])
        
        det = cls(
            animal_type=detection.get('class'),
            confidence=detection.get('confidence'),
            bbox_x1=x1,
            bbox_y1=y1,
            bbox_x2=x2,
            bbox_y2=y2,
            camera_id=location.get('camera_id') if location else None,
            location_name=location.get('name') if location else None,
            latitude=location.get('latitude') if location else None,
            longitude=location.get('longitude') if location else None
        )
        
        return det


class Alert(db.Model):
    """Alert notification model"""
    
    __tablename__ = 'alerts'
    
    id = db.Column(db.Integer, primary_key=True)
    detection_id = db.Column(db.Integer, db.ForeignKey('detections.id'))
    
    alert_type = db.Column(db.String(50), nullable=False)  # sms, led, audio
    message = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Recipient info
    recipient = db.Column(db.String(50))  # Phone number or device ID
    
    # Delivery status
    status = db.Column(db.String(20), default='pending')  # pending, sent, delivered, failed
    error_message = db.Column(db.Text)
    
    # Delivery metadata
    message_sid = db.Column(db.String(100))  # Twilio message SID
    delivered_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Alert {self.alert_type} - {self.status}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'detection_id': self.detection_id,
            'alert_type': self.alert_type,
            'message': self.message,
            'timestamp': self.timestamp.isoformat(),
            'recipient': self.recipient,
            'status': self.status,
            'delivered_at': self.delivered_at.isoformat() if self.delivered_at else None
        }


class SystemLog(db.Model):
    """System activity log"""
    
    __tablename__ = 'system_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    level = db.Column(db.String(20), default='INFO')  # INFO, WARNING, ERROR, CRITICAL
    component = db.Column(db.String(50))  # detector, alert, camera, etc.
    message = db.Column(db.Text, nullable=False)
    details = db.Column(db.Text)  # JSON string with additional details
    
    def __repr__(self):
        return f'<SystemLog {self.level} - {self.component}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'level': self.level,
            'component': self.component,
            'message': self.message,
            'details': json.loads(self.details) if self.details else None
        }
    
    @classmethod
    def create_log(cls, level: str, component: str, message: str, 
                   details: dict = None):
        """Create and save a log entry"""
        log = cls(
            level=level,
            component=component,
            message=message,
            details=json.dumps(details) if details else None
        )
        return log


class CameraConfig(db.Model):
    """Camera configuration model"""
    
    __tablename__ = 'camera_configs'
    
    id = db.Column(db.Integer, primary_key=True)
    camera_id = db.Column(db.Integer, unique=True, nullable=False)
    name = db.Column(db.String(100))
    location_name = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    
    # Settings
    resolution_width = db.Column(db.Integer, default=640)
    resolution_height = db.Column(db.Integer, default=480)
    fps = db.Column(db.Integer, default=30)
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    last_seen = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Camera {self.name}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'camera_id': self.camera_id,
            'name': self.name,
            'location': {
                'name': self.location_name,
                'latitude': self.latitude,
                'longitude': self.longitude
            },
            'settings': {
                'resolution': f"{self.resolution_width}x{self.resolution_height}",
                'fps': self.fps
            },
            'is_active': self.is_active,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None
        }


class Statistics(db.Model):
    """Aggregated statistics model"""
    
    __tablename__ = 'statistics'
    
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, unique=True, nullable=False)
    
    # Detection counts by animal type (stored as JSON)
    detection_counts = db.Column(db.Text)  # JSON: {"deer": 5, "cow": 3, ...}
    
    # Alert counts
    total_detections = db.Column(db.Integer, default=0)
    total_alerts_sent = db.Column(db.Integer, default=0)
    alerts_by_type = db.Column(db.Text)  # JSON: {"sms": 10, "led": 8, ...}
    
    # Peak hours
    peak_hour = db.Column(db.Integer)  # Hour with most detections (0-23)
    
    def __repr__(self):
        return f'<Statistics {self.date}>'
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'date': self.date.isoformat(),
            'total_detections': self.total_detections,
            'total_alerts_sent': self.total_alerts_sent,
            'detection_counts': json.loads(self.detection_counts) if self.detection_counts else {},
            'alerts_by_type': json.loads(self.alerts_by_type) if self.alerts_by_type else {},
            'peak_hour': self.peak_hour
        }


def init_database(app):
    """
    Initialize database with Flask app
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("✓ Database initialized successfully")


if __name__ == '__main__':
    # Test database models
    from flask import Flask
    
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_wildlife.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    init_database(app)
    
    print("Database models created successfully!")
