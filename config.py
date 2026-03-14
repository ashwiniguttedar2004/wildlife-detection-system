"""
Configuration module for Wildlife Detection System
Loads environment variables and provides configuration settings
"""

import os
from dotenv import load_dotenv
from datetime import timedelta

# Load environment variables
load_dotenv()


class Config:
    """Main configuration class"""
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG_MODE', 'true').lower() == 'true'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///wildlife_detection.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Camera Settings
    CAMERA_ID = int(os.getenv('CAMERA_ID', '0'))
    CAMERA_WIDTH = int(os.getenv('CAMERA_WIDTH', '640'))
    CAMERA_HEIGHT = int(os.getenv('CAMERA_HEIGHT', '480'))
    CAMERA_FPS = int(os.getenv('CAMERA_FPS', '30'))
    
    # YOLO Model Settings
    MODEL_PATH = os.getenv('MODEL_PATH', 'models/yolov8n.pt')
    CONFIDENCE_THRESHOLD = float(os.getenv('CONFIDENCE_THRESHOLD', '0.5'))
    IOU_THRESHOLD = float(os.getenv('IOU_THRESHOLD', '0.45'))
    DETECTION_CLASSES = os.getenv('DETECTION_CLASSES', '').split(',')
    
    # Twilio SMS Alert Settings
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')
    ALERT_PHONE_NUMBERS = [num.strip() for num in os.getenv('ALERT_PHONE_NUMBERS', '').split(',') if num.strip()]
    
    # LED Display Settings
    LED_ENABLED = os.getenv('LED_ENABLED', 'true').lower() == 'true'
    LED_PORT = os.getenv('LED_PORT', 'COM3')
    LED_BAUD_RATE = int(os.getenv('LED_BAUD_RATE', '9600'))
    
    # Audio Alert Settings
    AUDIO_ENABLED = os.getenv('AUDIO_ENABLED', 'true').lower() == 'true'
    AUDIO_VOLUME = float(os.getenv('AUDIO_VOLUME', '0.8'))
    
    # Location Settings
    DEFAULT_LATITUDE = float(os.getenv('DEFAULT_LATITUDE', '28.6139'))
    DEFAULT_LONGITUDE = float(os.getenv('DEFAULT_LONGITUDE', '77.2090'))
    LOCATION_NAME = os.getenv('LOCATION_NAME', 'Highway_NH44_Zone5')
    
    # Alert Settings
    ALERT_COOLDOWN_SECONDS = int(os.getenv('ALERT_COOLDOWN_SECONDS', '300'))
    MAX_ALERTS_PER_HOUR = int(os.getenv('MAX_ALERTS_PER_HOUR', '20'))
    ENABLE_SMS_ALERTS = os.getenv('ENABLE_SMS_ALERTS', 'true').lower() == 'true'
    ENABLE_AUDIO_ALERTS = os.getenv('ENABLE_AUDIO_ALERTS', 'true').lower() == 'true'
    ENABLE_LED_ALERTS = os.getenv('ENABLE_LED_ALERTS', 'true').lower() == 'true'
    
    # Dashboard Settings
    DASHBOARD_HOST = os.getenv('DASHBOARD_HOST', '0.0.0.0')
    DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', '5000'))
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    
    # Upload Settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_UPLOAD_SIZE = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'mp4', 'avi'}
    
    # Animal classes that should trigger alerts
    ANIMAL_CLASSES = ['bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 
                      'elephant', 'bear', 'zebra', 'giraffe']
    
    @classmethod
    def validate(cls):
        """Validate critical configuration settings"""
        warnings = []
        
        # Check Twilio credentials
        if cls.ENABLE_SMS_ALERTS and not cls.TWILIO_ACCOUNT_SID:
            warnings.append("Twilio Account SID not configured. SMS alerts will not work.")
        
        if cls.ENABLE_SMS_ALERTS and not cls.TWILIO_AUTH_TOKEN:
            warnings.append("Twilio Auth Token not configured. SMS alerts will not work.")
        
        # Check alert phone numbers
        if cls.ENABLE_SMS_ALERTS and not cls.ALERT_PHONE_NUMBERS:
            warnings.append("No alert phone numbers configured.")
        
        return warnings
    
    @classmethod
    def get_camera_settings(cls):
        """Get camera configuration as dictionary"""
        return {
            'camera_id': cls.CAMERA_ID,
            'width': cls.CAMERA_WIDTH,
            'height': cls.CAMERA_HEIGHT,
            'fps': cls.CAMERA_FPS
        }
    
    @classmethod
    def get_model_settings(cls):
        """Get model configuration as dictionary"""
        return {
            'model_path': cls.MODEL_PATH,
            'confidence_threshold': cls.CONFIDENCE_THRESHOLD,
            'iou_threshold': cls.IOU_THRESHOLD,
            'detection_classes': cls.DETECTION_CLASSES
        }
    
    @classmethod
    def to_dict(cls):
        """Export configuration as dictionary (excluding sensitive data)"""
        return {
            'camera': cls.get_camera_settings(),
            'model': cls.get_model_settings(),
            'location': {
                'latitude': cls.DEFAULT_LATITUDE,
                'longitude': cls.DEFAULT_LONGITUDE,
                'name': cls.LOCATION_NAME
            },
            'alerts': {
                'sms_enabled': cls.ENABLE_SMS_ALERTS,
                'audio_enabled': cls.ENABLE_AUDIO_ALERTS,
                'led_enabled': cls.ENABLE_LED_ALERTS,
                'cooldown_seconds': cls.ALERT_COOLDOWN_SECONDS
            }
        }
