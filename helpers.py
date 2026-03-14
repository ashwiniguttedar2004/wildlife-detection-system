"""
Utility Helper Functions for Wildlife Detection System
"""

import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import cv2
import numpy as np


def ensure_directory(path: str) -> None:
    """
    Create directory if it doesn't exist
    
    Args:
        path: Directory path to create
    """
    os.makedirs(path, exist_ok=True)


def save_detection_image(frame: np.ndarray, detection: Dict, 
                        output_dir: str = 'static/uploads') -> str:
    """
    Save frame with detection annotations
    
    Args:
        frame: Image frame
        detection: Detection dictionary
        output_dir: Output directory
        
    Returns:
        Path to saved image
    """
    ensure_directory(output_dir)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"detection_{detection['class']}_{timestamp}.jpg"
    filepath = os.path.join(output_dir, filename)
    
    cv2.imwrite(filepath, frame)
    
    return filepath


def calculate_distance_from_bbox(bbox: List[int], 
                                 camera_params: Dict) -> float:
    """
    Estimate distance of object from camera using bounding box
    
    Args:
        bbox: Bounding box [x1, y1, x2, y2]
        camera_params: Camera parameters (focal_length, sensor_width, etc.)
        
    Returns:
        Estimated distance in meters (approximate)
    """
    # Simple estimation based on bounding box size
    # This is a rough approximation - real implementation would need
    # proper camera calibration and known object size
    
    x1, y1, x2, y2 = bbox
    object_width_pixels = x2 - x1
    
    # Average animal width assumption (in meters)
    assumed_width = 0.5  # meters
    
    # Focal length (pixels) - would need camera calibration
    focal_length = 800  # pixels (example value)
    
    # Distance estimation using similar triangles
    if object_width_pixels > 0:
        distance = (assumed_width * focal_length) / object_width_pixels
        return round(distance, 2)
    
    return 0.0


def get_time_bucket(timestamp: datetime, bucket_minutes: int = 60) -> str:
    """
    Group timestamp into time buckets for statistics
    
    Args:
        timestamp: Datetime object
        bucket_minutes: Bucket size in minutes
        
    Returns:
        Time bucket string
    """
    # Round down to nearest bucket
    minute = (timestamp.minute // bucket_minutes) * bucket_minutes
    bucket = timestamp.replace(minute=minute, second=0, microsecond=0)
    
    return bucket.strftime('%Y-%m-%d %H:%M')


def format_alert_message(animal_type: str, confidence: float, 
                        location: str = None) -> str:
    """
    Format alert message for SMS/notification
    
    Args:
        animal_type: Type of animal detected
        confidence: Detection confidence
        location: Location name
        
    Returns:
        Formatted message string
    """
    confidence_pct = int(confidence * 100)
    
    if location:
        message = (
            f"🚨 WILDLIFE ALERT 🚨\n"
            f"Animal: {animal_type.upper()}\n"
            f"Confidence: {confidence_pct}%\n"
            f"Location: {location}\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"Drive carefully! Slow down and watch for wildlife."
        )
    else:
        message = (
            f"🚨 WILDLIFE ALERT 🚨\n"
            f"Animal: {animal_type.upper()}\n"
            f"Confidence: {confidence_pct}%\n"
            f"Time: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"Drive carefully!"
        )
    
    return message


def filter_detections_by_confidence(detections: List[Dict], 
                                   threshold: float) -> List[Dict]:
    """
    Filter detections by confidence threshold
    
    Args:
        detections: List of detections
        threshold: Minimum confidence threshold
        
    Returns:
        Filtered detections list
    """
    return [det for det in detections if det.get('confidence', 0) >= threshold]


def filter_detections_by_class(detections: List[Dict], 
                              classes: List[str]) -> List[Dict]:
    """
    Filter detections by animal classes
    
    Args:
        detections: List of detections
        classes: List of allowed classes
        
    Returns:
        Filtered detections list
    """
    return [det for det in detections if det.get('class') in classes]


def group_detections_by_time(detections: List[Dict], 
                            group_seconds: int = 300) -> List[List[Dict]]:
    """
    Group detections that occurred close together in time
    
    Args:
        detections: List of detections
        group_seconds: Time window in seconds
        
    Returns:
        List of detection groups
    """
    if not detections:
        return []
    
    # Sort by timestamp
    sorted_detections = sorted(
        detections,
        key=lambda x: x.get('timestamp', '')
    )
    
    groups = []
    current_group = [sorted_detections[0]]
    
    for i in range(1, len(sorted_detections)):
        prev_time = datetime.fromisoformat(current_group[-1]['timestamp'])
        curr_time = datetime.fromisoformat(sorted_detections[i]['timestamp'])
        
        time_diff = (curr_time - prev_time).total_seconds()
        
        if time_diff <= group_seconds:
            current_group.append(sorted_detections[i])
        else:
            groups.append(current_group)
            current_group = [sorted_detections[i]]
    
    groups.append(current_group)
    
    return groups


def deduplicate_detections(detections: List[Dict], 
                          time_window: int = 5,
                          iou_threshold: float = 0.7) -> List[Dict]:
    """
    Remove duplicate detections of same animal
    
    Args:
        detections: List of detections
        time_window: Time window in seconds
        iou_threshold: IoU threshold for considering same detection
        
    Returns:
        Deduplicated detections list
    """
    if not detections:
        return []
    
    def calculate_iou(box1: List[int], box2: List[int]) -> float:
        """Calculate Intersection over Union"""
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])
        
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        
        union = area1 + area2 - intersection
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    deduplicated = []
    
    for detection in detections:
        is_duplicate = False
        
        for existing in deduplicated:
            # Check if same class
            if detection['class'] != existing['class']:
                continue
            
            # Check time window
            det_time = datetime.fromisoformat(detection['timestamp'])
            exist_time = datetime.fromisoformat(existing['timestamp'])
            time_diff = abs((det_time - exist_time).total_seconds())
            
            if time_diff > time_window:
                continue
            
            # Check IoU
            iou = calculate_iou(detection['bbox'], existing['bbox'])
            
            if iou >= iou_threshold:
                is_duplicate = True
                break
        
        if not is_duplicate:
            deduplicated.append(detection)
    
    return deduplicated


def load_json_file(filepath: str) -> Optional[Dict]:
    """
    Load JSON file
    
    Args:
        filepath: Path to JSON file
        
    Returns:
        Parsed JSON or None if error
    """
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON file: {e}")
        return None


def save_json_file(data: Dict, filepath: str) -> bool:
    """
    Save data to JSON file
    
    Args:
        data: Data to save
        filepath: Output file path
        
    Returns:
        True if successful
    """
    try:
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving JSON file: {e}")
        return False


def resize_frame(frame: np.ndarray, max_width: int = 640) -> np.ndarray:
    """
    Resize frame while maintaining aspect ratio
    
    Args:
        frame: Input frame
        max_width: Maximum width
        
    Returns:
        Resized frame
    """
    height, width = frame.shape[:2]
    
    if width <= max_width:
        return frame
    
    scale = max_width / width
    new_height = int(height * scale)
    
    return cv2.resize(frame, (max_width, new_height))


def add_info_text(frame: np.ndarray, text: str, 
                 position: str = 'top-left') -> np.ndarray:
    """
    Add informational text overlay to frame
    
    Args:
        frame: Input frame
        text: Text to add
        position: Position ('top-left', 'top-right', 'bottom-left', 'bottom-right')
        
    Returns:
        Frame with text overlay
    """
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2
    
    # Get text size
    (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
    
    # Calculate position
    height, width = frame.shape[:2]
    padding = 10
    
    if position == 'top-left':
        x, y = padding, text_height + padding
    elif position == 'top-right':
        x, y = width - text_width - padding, text_height + padding
    elif position == 'bottom-left':
        x, y = padding, height - padding
    elif position == 'bottom-right':
        x, y = width - text_width - padding, height - padding
    else:
        x, y = padding, text_height + padding
    
    # Draw background rectangle
    cv2.rectangle(
        frame,
        (x - 5, y - text_height - 5),
        (x + text_width + 5, y + 5),
        (0, 0, 0),
        cv2.FILLED
    )
    
    # Draw text
    cv2.putText(
        frame,
        text,
        (x, y),
        font,
        font_scale,
        (0, 255, 0),
        thickness
    )
    
    return frame


if __name__ == '__main__':
    # Test utility functions
    print("Testing utility functions...")
    
    # Test time bucket
    now = datetime.now()
    bucket = get_time_bucket(now)
    print(f"Time bucket: {bucket}")
    
    # Test alert message formatting
    message = format_alert_message('deer', 0.95, 'Highway NH44')
    print(f"\nAlert message:\n{message}")
    
    print("\n✓ Utility functions tested successfully!")
