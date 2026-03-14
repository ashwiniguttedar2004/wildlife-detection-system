"""
Database Initialization Script
Creates and populates the database with initial data
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from database.models import db, Detection, Alert, SystemLog, CameraConfig, Statistics


def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)
    
    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///wildlife_detection.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'wildlife-detection-secret-key'
    
    return app


def init_db(app):
    """
    Initialize database tables
    
    Args:
        app: Flask application instance
    """
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("✓ Database tables created successfully")


def add_sample_data(detections_count: int = 50):
    """
    Add sample data for testing
    
    Args:
        detections_count: Number of sample detections to create
    """
    app = create_app()
    
    with app.app_context():
        print("\nAdding sample data...")
        
        # Sample animal types
        animals = ['deer', 'cow', 'dog', 'elephant', 'bear', 'horse', 'sheep']
        locations = [
            ('Highway NH44 Zone1', 28.6139, 77.2090),
            ('Forest Road Alpha', 28.6200, 77.2150),
            ('Wildlife Corridor B', 28.6050, 77.2000),
            ('Village Road Entry', 28.6300, 77.2200)
        ]
        
        # Create sample detections
        for i in range(detections_count):
            animal = random.choice(animals)
            location = random.choice(locations)
            
            timestamp = datetime.now() - timedelta(
                hours=random.randint(0, 72),
                minutes=random.randint(0, 59)
            )
            
            detection = Detection(
                animal_type=animal,
                confidence=random.uniform(0.65, 0.99),
                timestamp=timestamp,
                bbox_x1=random.randint(50, 200),
                bbox_y1=random.randint(50, 150),
                bbox_x2=random.randint(300, 500),
                bbox_y2=random.randint(200, 350),
                location_name=location[0],
                latitude=location[1],
                longitude=location[2],
                camera_id=0
            )
            
            db.session.add(detection)
        
        db.session.commit()
        print(f"✓ Added {detections_count} sample detections")
        
        # Create sample alerts
        detections = Detection.query.all()
        
        for detection in detections[:20]:  # Create alerts for first 20 detections
            alert_types = ['sms', 'led', 'audio']
            alert_type = random.choice(alert_types)
            
            alert = Alert(
                detection_id=detection.id,
                alert_type=alert_type,
                message=f"Animal detected: {detection.animal_type}",
                recipient='+919xxxxxxx' if alert_type == 'sms' else None,
                status=random.choice(['sent', 'delivered']),
                timestamp=detection.timestamp + timedelta(seconds=5)
            )
            
            db.session.add(alert)
        
        db.session.commit()
        print(f"✓ Added sample alerts")
        
        # Create sample camera config
        camera = CameraConfig(
            camera_id=0,
            name='Main Highway Camera',
            location_name='Highway NH44 Zone1',
            latitude=28.6139,
            longitude=77.2090,
            resolution_width=640,
            resolution_height=480,
            fps=30,
            is_active=True,
            last_seen=datetime.now()
        )
        
        db.session.add(camera)
        db.session.commit()
        print("✓ Added camera configuration")
        
        # Create system logs
        log_messages = [
            ('INFO', 'detector', 'System started'),
            ('INFO', 'camera', 'Camera initialized'),
            ('INFO', 'alerts', 'SMS service configured'),
            ('WARNING', 'detector', 'Low confidence detection filtered'),
            ('INFO', 'system', 'Database backup completed')
        ]
        
        for level, component, message in log_messages:
            log = SystemLog.create_log(level, component, message)
            log.timestamp = datetime.now() - timedelta(minutes=random.randint(1, 100))
            db.session.add(log)
        
        db.session.commit()
        print("✓ Added system logs")


def clear_database():
    """Clear all data from database"""
    app = create_app()
    
    with app.app_context():
        print("\nClearing database...")
        
        # Delete all records
        db.session.query(Alert).delete()
        db.session.query(Detection).delete()
        db.session.query(SystemLog).delete()
        db.session.query(CameraConfig).delete()
        db.session.query(Statistics).delete()
        
        db.session.commit()
        print("✓ Database cleared")


def get_database_stats():
    """Get database statistics"""
    app = create_app()
    
    with app.app_context():
        stats = {
            'total_detections': Detection.query.count(),
            'total_alerts': Alert.query.count(),
            'total_logs': SystemLog.query.count(),
            'cameras': CameraConfig.query.count()
        }
        
        print("\n" + "=" * 50)
        print("DATABASE STATISTICS")
        print("=" * 50)
        print(f"Total Detections: {stats['total_detections']}")
        print(f"Total Alerts: {stats['total_alerts']}")
        print(f"Total Logs: {stats['total_logs']}")
        print(f"Cameras Configured: {stats['cameras']}")
        print("=" * 50)
        
        return stats


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialize Wildlife Detection Database')
    parser.add_argument('--clear', action='store_true', help='Clear all data')
    parser.add_argument('--sample', type=int, help='Add sample data (specify count)')
    parser.add_argument('--stats', action='store_true', help='Show statistics')
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("Wildlife Detection System - Database Tool")
    print("=" * 50)
    
    # Always ensure tables exist
    app = create_app()
    init_db(app)
    
    if args.clear:
        clear_database()
    
    if args.sample:
        add_sample_data(args.sample)
    
    if args.stats or not (args.clear or args.sample):
        get_database_stats()
    
    print("\n✓ Database initialization complete!")
