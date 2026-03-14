"""
Demo Script for Wildlife Detection System
Demonstrates system capabilities with sample data
"""

import os
import sys
import time
import cv2
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from models.animal_detector import AnimalDetector, download_yolo_model
from alerts.sms_alert import get_sms_service
from alerts.led_controller import get_led_controller
from alerts.audio_alert import get_audio_service
from utils.video_processor import VideoProcessor


def print_banner():
    """Print welcome banner"""
    print("\n" + "=" * 70)
    print("🦌 WILDLIFE DETECTION SYSTEM - DEMO MODE")
    print("=" * 70)
    print()


def test_model_loading():
    """Test YOLO model loading"""
    print("\n[TEST 1] Loading AI Model...")
    print("-" * 70)
    
    try:
        # Check if model exists
        if not os.path.exists(Config.MODEL_PATH):
            print(f"Model not found at {Config.MODEL_PATH}")
            print("Downloading model...")
            download_yolo_model()
        
        # Load detector
        detector = AnimalDetector(
            model_path=Config.MODEL_PATH,
            confidence_threshold=Config.CONFIDENCE_THRESHOLD
        )
        
        if detector.is_loaded:
            print("✓ Model loaded successfully")
            print(f"  Model: {Config.MODEL_PATH}")
            print(f"  Confidence threshold: {Config.CONFIDENCE_THRESHOLD}")
            return detector
        else:
            print("✗ Failed to load model")
            return None
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return None


def test_image_detection(detector):
    """Test detection on sample image"""
    print("\n[TEST 2] Image Detection Test...")
    print("-" * 70)
    
    # Create a test image (or use existing one)
    test_image_path = 'data/samples/test_image.jpg'
    
    if not os.path.exists(test_image_path):
        print(f"No test image found at {test_image_path}")
        print("Skipping image detection test")
        return
    
    try:
        print(f"Processing image: {test_image_path}")
        
        # Run detection
        annotated_frame, detections = detector.detect_image(test_image_path)
        
        # Save result
        output_path = 'data/samples/detection_result.jpg'
        cv2.imwrite(output_path, annotated_frame)
        
        print(f"✓ Detection complete!")
        print(f"  Animals detected: {len(detections)}")
        
        if detections:
            for det in detections:
                print(f"    - {det['class']}: {det['confidence']:.2%} confidence")
        
        print(f"  Result saved to: {output_path}")
        
    except Exception as e:
        print(f"✗ Error: {e}")


def test_camera_detection(detector):
    """Test real-time camera detection"""
    print("\n[TEST 3] Real-time Camera Detection...")
    print("-" * 70)
    
    print("Starting camera feed...")
    print("Press 'q' to exit detection mode")
    
    try:
        detector.detect_stream(camera_id=Config.CAMERA_ID)
        print("✓ Camera detection stopped")
    except KeyboardInterrupt:
        print("\n✓ Detection interrupted by user")
    except Exception as e:
        print(f"✗ Error: {e}")


def test_sms_alerts():
    """Test SMS alert system"""
    print("\n[TEST 4] SMS Alert System...")
    print("-" * 70)
    
    sms_service = get_sms_service()
    
    if not sms_service.is_configured:
        print("⚠ SMS service not configured")
        print("  Please update .env file with Twilio credentials")
        return
    
    print("SMS Service Status:")
    print(f"  Configured: {sms_service.is_configured}")
    print(f"  Alert numbers: {len(sms_service.alert_numbers)}")
    
    # Send test message
    choice = input("\nSend test SMS? (y/n): ").lower()
    
    if choice == 'y':
        print("Sending test SMS...")
        result = sms_service.test_service()
        
        if result.get('success'):
            print("✓ Test SMS sent successfully!")
        else:
            print(f"✗ Failed to send SMS: {result.get('error')}")


def test_led_display():
    """Test LED display system"""
    print("\n[TEST 5] LED Display System...")
    print("-" * 70)
    
    led_controller = get_led_controller(simulated=True)
    
    print("LED Controller Status:")
    print(f"  Enabled: {led_controller.enabled}")
    print(f"  Connected: {led_controller.is_connected}")
    
    # Test warning message
    print("\nTesting warning message...")
    led_controller.display_warning("DEER")
    time.sleep(2)
    
    led_controller.clear_display()
    print("✓ LED display test complete")


def test_audio_alerts():
    """Test audio alert system"""
    print("\n[TEST 6] Audio Alert System...")
    print("-" * 70)
    
    audio_service = get_audio_service()
    
    print("Audio Service Status:")
    print(f"  Enabled: {audio_service.enabled}")
    print(f"  Volume: {audio_service.volume * 100:.0f}%")
    
    # Test audio
    choice = input("\nTest audio alerts? (y/n): ").lower()
    
    if choice == 'y':
        print("Playing test sounds...")
        audio_service.test_audio()
        print("✓ Audio test complete")


def run_demo_sequence():
    """Run complete demo sequence"""
    print_banner()
    
    print("This demo will test all system components:")
    print("  1. AI Model Loading")
    print("  2. Image Detection")
    print("  3. Real-time Camera Detection")
    print("  4. SMS Alerts")
    print("  5. LED Display")
    print("  6. Audio Alerts")
    print()
    
    choice = input("Continue with demo? (y/n): ").lower()
    
    if choice != 'y':
        print("Demo cancelled.")
        return
    
    # Test 1: Load model
    detector = test_model_loading()
    
    if detector is None:
        print("\n✗ Cannot continue without model. Exiting.")
        return
    
    # Test 2: Image detection
    test_image_detection(detector)
    
    # Test 3: Camera detection (optional)
    print("\n" + "=" * 70)
    print("Next test: Real-time camera detection")
    print("This will open your webcam for animal detection")
    choice = input("Continue? (y/n): ").lower()
    
    if choice == 'y':
        test_camera_detection(detector)
    
    # Test 4: SMS alerts
    print("\n" + "=" * 70)
    test_sms_alerts()
    
    # Test 5: LED display
    print("\n" + "=" * 70)
    test_led_display()
    
    # Test 6: Audio alerts
    print("\n" + "=" * 70)
    test_audio_alerts()
    
    # Demo complete
    print("\n" + "=" * 70)
    print("🎉 DEMO COMPLETE!")
    print("=" * 70)
    print("\nAll system components have been tested.")
    print("\nNext steps:")
    print("  1. Update .env file with your configuration")
    print("  2. Run main application: python app.py")
    print("  3. Access dashboard: http://localhost:5000")
    print()


if __name__ == '__main__':
    try:
        run_demo_sequence()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n\nError during demo: {e}")
        import traceback
        traceback.print_exc()
