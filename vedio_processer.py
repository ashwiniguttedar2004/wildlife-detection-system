"""
Video Processing Pipeline
Handles camera input, frame preprocessing, and stream management
"""

import cv2
import numpy as np
from datetime import datetime
import threading
import queue
from typing import Optional, Tuple, Generator
from config import Config


class VideoProcessor:
    """Handles video capture and preprocessing"""
    
    def __init__(self, camera_id: int = None, width: int = None, 
                 height: int = None, fps: int = None):
        """
        Initialize video processor
        
        Args:
            camera_id: Camera device ID (default from config)
            width: Frame width (default from config)
            height: Frame height (default from config)
            fps: Frames per second (default from config)
        """
        self.camera_id = camera_id if camera_id is not None else Config.CAMERA_ID
        self.width = width or Config.CAMERA_WIDTH
        self.height = height or Config.CAMERA_HEIGHT
        self.fps = fps or Config.CAMERA_FPS
        
        self.cap = None
        self.is_running = False
        self.frame_queue = queue.Queue(maxsize=10)
        self.processed_frame_queue = queue.Queue(maxsize=10)
        
        # Statistics
        self.frames_captured = 0
        self.frames_processed = 0
        self.start_time = None
    
    def start(self) -> bool:
        """
        Start video capture
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                print(f"Error: Cannot open camera {self.camera_id}")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            self.is_running = True
            self.start_time = datetime.now()
            
            # Start capture thread
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            
            print(f"✓ Camera started successfully")
            print(f"  Resolution: {self.width}x{self.height}")
            print(f"  FPS: {self.fps}")
            
            return True
            
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def _capture_loop(self) -> None:
        """Background thread for capturing frames"""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    print("Warning: Failed to capture frame")
                    continue
                
                # Add timestamp to frame
                self._add_timestamp(frame)
                
                # Put frame in queue (non-blocking)
                try:
                    self.frame_queue.put_nowait(frame)
                    self.frames_captured += 1
                except queue.Full:
                    pass  # Skip frame if queue is full
                    
            except Exception as e:
                print(f"Capture error: {e}")
                break
    
    def _add_timestamp(self, frame: np.ndarray) -> None:
        """Add timestamp overlay to frame"""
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
    
    def get_frame(self) -> Optional[np.ndarray]:
        """
        Get next captured frame
        
        Returns:
            Frame or None if not available
        """
        try:
            return self.frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def put_processed_frame(self, frame: np.ndarray) -> None:
        """
        Store processed frame with detections
        
        Args:
            frame: Processed frame with annotations
        """
        try:
            self.processed_frame_queue.put_nowait(frame)
            self.frames_processed += 1
        except queue.Full:
            pass
    
    def get_processed_frame(self) -> Optional[np.ndarray]:
        """
        Get next processed frame
        
        Returns:
            Processed frame or None
        """
        try:
            return self.processed_frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def stop(self) -> None:
        """Stop video capture"""
        self.is_running = False
        
        if hasattr(self, 'capture_thread'):
            self.capture_thread.join(timeout=2.0)
        
        if self.cap is not None:
            self.cap.release()
        
        print("Camera stopped")
    
    def get_statistics(self) -> dict:
        """
        Get capture statistics
        
        Returns:
            Dictionary with statistics
        """
        elapsed_time = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        return {
            'frames_captured': self.frames_captured,
            'frames_processed': self.frames_processed,
            'elapsed_seconds': elapsed_time,
            'avg_fps': self.frames_captured / elapsed_time if elapsed_time > 0 else 0,
            'queue_size': self.frame_queue.qsize(),
            'processed_queue_size': self.processed_frame_queue.qsize()
        }
    
    def read_frame_blocking(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a frame directly from camera (blocking)
        
        Returns:
            Tuple of (success, frame)
        """
        if self.cap is None:
            return False, None
        
        ret, frame = self.cap.read()
        
        if ret:
            self._add_timestamp(frame)
            self.frames_captured += 1
        
        return ret, frame


class StreamProcessor:
    """High-level stream processor with detection integration"""
    
    def __init__(self, detector=None):
        """
        Initialize stream processor
        
        Args:
            detector: AnimalDetector instance
        """
        self.detector = detector
        self.video_processor = None
    
    def process_stream(self, show_display: bool = True) -> None:
        """
        Process video stream with real-time detection
        
        Args:
            show_display: Whether to show display window
        """
        self.video_processor = VideoProcessor()
        
        if not self.video_processor.start():
            return
        
        print("Processing stream... Press 'q' to quit")
        
        try:
            while True:
                # Get frame
                frame = self.video_processor.get_frame()
                
                if frame is None:
                    continue
                
                # Run detection if detector available
                if self.detector:
                    detections = self.detector.detect(frame)
                    annotated_frame = self.detector.draw_detections(frame, detections)
                else:
                    annotated_frame = frame
                    detections = []
                
                # Store processed frame
                self.video_processor.put_processed_frame(annotated_frame)
                
                # Display if requested
                if show_display:
                    cv2.imshow('Wildlife Detection', annotated_frame)
                    
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
        
        except KeyboardInterrupt:
            print("\nStopping stream...")
        
        finally:
            self.video_processor.stop()
            cv2.destroyAllWindows()
    
    def get_live_feed(self) -> Generator[Tuple[np.ndarray, list], None, None]:
        """
        Generator for live feed with detections
        
        Yields:
            Tuple of (frame, detections)
        """
        self.video_processor = VideoProcessor()
        
        if not self.video_processor.start():
            return
        
        try:
            while True:
                frame = self.video_processor.get_frame()
                
                if frame is None:
                    continue
                
                if self.detector:
                    detections = self.detector.detect(frame)
                    annotated_frame = self.detector.draw_detections(frame, detections)
                    yield annotated_frame, detections
                else:
                    yield frame, []
        
        finally:
            self.video_processor.stop()


if __name__ == '__main__':
    # Test video processor
    processor = VideoProcessor()
    
    if processor.start():
        print("Press 'q' to quit")
        
        try:
            while True:
                frame = processor.get_frame()
                
                if frame is not None:
                    cv2.imshow('Video Processor Test', frame)
                    
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
        finally:
            processor.stop()
            cv2.destroyAllWindows()
