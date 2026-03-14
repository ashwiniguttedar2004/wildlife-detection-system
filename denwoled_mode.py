"""
Download YOLOv8 model for animal detection
"""

from ultralytics import YOLO
import os


def download_model(model_name: str = 'yolov8n.pt', save_dir: str = 'models'):
    """
    Download YOLOv8 model weights
    
    Args:
        model_name: Model variant to download
                   Options: yolov8n, yolov8s, yolov8m, yolov8l, yolov8x
                   (n=nano, s=small, m=medium, l=large, x=extra-large)
        save_dir: Directory to save the model
    """
    # Create directory if it doesn't exist
    os.makedirs(save_dir, exist_ok=True)
    
    print(f"Downloading {model_name} model...")
    print("This may take a few minutes depending on your internet connection.")
    
    try:
        # Load/download the model
        model = YOLO(model_name)
        
        # Get the full path where model is saved
        model_path = os.path.join(os.getcwd(), save_dir, model_name)
        
        print(f"\n✓ Model downloaded successfully!")
        print(f"Model path: {model_path}")
        print(f"\nModel Information:")
        print(f"  - Name: {model_name}")
        print(f"  - Type: YOLOv8 Object Detection")
        print(f"  - Classes: 80 COCO classes (including 10 animal classes)")
        print(f"  - Input size: 640x640")
        
        return model_path
        
    except Exception as e:
        print(f"\n✗ Error downloading model: {e}")
        print("\nPlease check your internet connection and try again.")
        raise


if __name__ == '__main__':
    import sys
    
    # Default model
    model_name = 'yolov8n.pt'
    
    # Allow custom model selection via command line
    if len(sys.argv) > 1:
        model_name = sys.argv[1]
    
    print("=" * 60)
    print("YOLOv8 Model Downloader for Wildlife Detection System")
    print("=" * 60)
    print()
    
    print("Available models:")
    print("  - yolov8n.pt (Nano) - Fastest, recommended for real-time")
    print("  - yolov8s.pt (Small) - Balanced speed and accuracy")
    print("  - yolov8m.pt (Medium) - Better accuracy, slower")
    print("  - yolov8l.pt (Large) - High accuracy, slower")
    print("  - yolov8x.pt (Extra-large) - Best accuracy, slowest")
    print()
    
    choice = input(f"Press Enter to download {model_name}, or type model name: ").strip()
    
    if choice:
        model_name = choice
    
    download_model(model_name)
    
    print("\n" + "=" * 60)
    print("Next steps:")
    print("1. Run the main application: python app.py")
    print("2. Or test detection: python demo.py")
    print("=" * 60)
