"""
Animal Detection Module using YOLOv8
Handles real-time animal detection from camera or video streams
"""

import cv2
import numpy as np
from ultralytics import YOLO
from datetime import datetime
import threading
from typing import List, Dict, Optional, Tuple


class AnimalDetector:
    """Main animal detection class using YOLOv8"""
    
    def __init__(self, model_path: str = 'models/yolov8n.pt', 
                 confidence_threshold: float = 0.5,
                 iou_threshold: float = 0.45):
        """
        Initialize the animal detector
        
        Args:
            model_path: Path to YOLOv8 model weights
            confidence_threshold: Minimum confidence for detections
            iou_threshold: IoU threshold for non-maximum suppression
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        
        # Load model
        try:
            self.model = YOLO(model_path)
            self.model_loaded = True
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model_loaded = False
            self.model = None
        
        # Animal classes to detect (COCO dataset indices)
        self.animal_classes = {
            16: 'bird',
            17: 'cat',
            18: 'dog',
            19: 'horse',
            20: 'sheep',
            21: 'cow',
            22: 'elephant',
            23: 'bear',
            24: 'zebra',
            25: 'giraffe'
        }
        
        # Detection tracking
        self.detections_buffer = []
        self.max_buffer_size = 100
        
        # Threading for async processing
        self.lock = threading.Lock()
    
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect animals in a single frame
        
        Args:
            frame: OpenCV frame (BGR format)
            
        Returns:
            List of detection dictionaries with bbox, class, confidence
        """
        if not self.model_loaded or self.model is None:
            return []
        
        # Run inference
        results = self.model(frame, conf=self.confidence_threshold, 
                            iou=self.iou_threshold, verbose=False)
        
        detections = []
        
        for result in results:
            if result.boxes is None:
                continue
                
            boxes = result.boxes
            
            for i in range(len(boxes)):
                box = boxes[i]
                
                # Get class index and name
                cls_idx = int(box.cls[0])
                
                # Check if it's an animal class
                if cls_idx in self.animal_classes:
                    class_name = self.animal_classes[cls_idx]
                    confidence = float(box.conf[0])
                    
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    
                    detection = {
                        'class': class_name,
                        'class_index': cls_idx,
                        'confidence': confidence,
                        'bbox': [x1, y1, x2, y2],
                        'timestamp': datetime.now().isoformat(),
                        'frame_shape': frame.shape[:2]
                    }
                    
                    detections.append(detection)
        
        # Store in buffer
        with self.lock:
            self.detections_buffer.extend(detections)
            if len(self.detections_buffer) > self.max_buffer_size:
                self.detections_buffer = self.detections_buffer[-self.max_buffer_size:]
        
        return detections
    
    def detect_stream(self, camera_id: int = 0) -> None:
        """
        Run detection on a video stream
        
        Args:
            camera_id: Camera device ID
        """
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            print(f"Error: Cannot open camera {camera_id}")
            return
        
        print("Starting animal detection stream... Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("Failed to grab frame")
                break
            
            # Detect animals
            detections = self.detect(frame)
            
            # Draw detections on frame
            annotated_frame = self.draw_detections(frame, detections)
            
            # Display
            cv2.imshow('Wildlife Detection System', annotated_frame)
            
            # Exit on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes and labels on frame
        
        Args:
            frame: Original frame
            detections: List of detection dictionaries
            
        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class']
            confidence = det['confidence']
            
            # Generate color based on class
            color = self._get_color_for_class(class_name)
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw label background
            label = f"{class_name}: {confidence:.2f}"
            (label_width, label_height), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            
            cv2.rectangle(
                annotated_frame,
                (x1, y1 - label_height - 10),
                (x1 + label_width, y1),
                color,
                cv2.FILLED
            )
            
            # Draw label text
            cv2.putText(
                annotated_frame,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
        
        return annotated_frame
    
    def _get_color_for_class(self, class_name: str) -> Tuple[int, int, int]:
        """
        Get a consistent color for each animal class
        
        Args:
            class_name: Name of the animal class
            
        Returns:
            BGR color tuple
        """
        color_map = {
            'bird': (0, 255, 0),      # Green
            'cat': (255, 0, 0),       # Blue
            'dog': (255, 0, 255),     # Magenta
            'horse': (0, 255, 255),   # Yellow
            'sheep': (255, 255, 0),   # Cyan
            'cow': (0, 128, 255),     # Orange
            'elephant': (128, 0, 128),# Purple
            'bear': (0, 0, 128),      # Dark Red
            'zebra': (128, 128, 0),   # Teal
            'giraffe': (255, 128, 0)  # Blue-Orange
        }
        
        return color_map.get(class_name, (255, 255, 255))  # Default: White
    
    def get_recent_detections(self, limit: int = 10) -> List[Dict]:
        """
        Get most recent detections from buffer
        
        Args:
            limit: Maximum number of detections to return
            
        Returns:
            List of recent detections
        """
        with self.lock:
            return self.detections_buffer[-limit:]
    
    def clear_buffer(self) -> None:
        """Clear the detections buffer"""
        with self.lock:
            self.detections_buffer = []
    
    def detect_image(self, image_path: str) -> Tuple[np.ndarray, List[Dict]]:
        """
        Detect animals in a static image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Tuple of (annotated image, detections list)
        """
        frame = cv2.imread(image_path)
        
        if frame is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        detections = self.detect(frame)
        annotated_frame = self.draw_detections(frame, detections)
        
        return annotated_frame, detections
    
    def save_annotated_image(self, image_path: str, output_path: str) -> List[Dict]:
        """
        Detect animals in image and save annotated result
        
        Args:
            image_path: Path to input image
            output_path: Path to save annotated image
            
        Returns:
            List of detections
        """
        annotated_frame, detections = self.detect_image(image_path)
        cv2.imwrite(output_path, annotated_frame)
        
        print(f"Saved annotated image to: {output_path}")
        print(f"Detected {len(detections)} animal(s)")
        
        return detections
    
    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model_loaded


def download_yolo_model(model_name: str = 'yolov8n.pt', save_dir: str = 'models') -> str:
    """
    Download YOLOv8 model
    
    Args:
        model_name: Model variant (yolov8n, yolov8s, yolov8m, yolov8l, yolov8x)
        save_dir: Directory to save model
        
    Returns:
        Path to downloaded model
    """
    import os
    
    os.makedirs(save_dir, exist_ok=True)
    model_path = os.path.join(save_dir, model_name)
    
    try:
        model = YOLO(model_name)
        print(f"Model downloaded successfully: {model_path}")
        return model_path
    except Exception as e:
        print(f"Error downloading model: {e}")
        raise


if __name__ == '__main__':
    # Example usage
    import sys
    
    # Download model if needed
    model_path = download_yolo_model()
    
    # Create detector
    detector = AnimalDetector(model_path=model_path)
    
    if len(sys.argv) > 1:
        # Process image
        image_path = sys.argv[1]
        detections = detector.save_annotated_image(image_path, 'output.jpg')
    else:
        # Run camera stream
        detector.detect_stream()
