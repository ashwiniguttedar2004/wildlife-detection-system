"""
LED Display Controller
Controls LED warning boards for roadside alerts
"""

import serial
import time
from typing import Optional, List
from config import Config


class LEDController:
    """Controls LED display boards for wildlife warnings"""
    
    def __init__(self, port: str = None, baud_rate: int = None):
        """
        Initialize LED controller
        
        Args:
            port: Serial port (e.g., 'COM3', '/dev/ttyUSB0')
            baud_rate: Baud rate for serial communication
        """
        self.port = port or Config.LED_PORT
        self.baud_rate = baud_rate or Config.LED_BAUD_RATE
        self.enabled = Config.LED_ENABLED
        
        self.serial_conn = None
        self.is_connected = False
        
        # Message settings
        self.default_scroll_speed = 2
        self.default_brightness = 80
        
        # Connect to LED display
        if self.enabled:
            self._connect()
    
    def _connect(self) -> bool:
        """
        Establish serial connection to LED display
        
        Returns:
            True if successful
        """
        try:
            self.serial_conn = serial.Serial(
                self.port,
                self.baud_rate,
                timeout=1
            )
            self.is_connected = True
            print(f"✓ LED Controller connected on {self.port}")
            return True
        except Exception as e:
            print(f"⚠ LED Controller not connected: {e}")
            self.is_connected = False
            return False
    
    def display_message(self, message: str, scroll: bool = True,
                       brightness: int = None) -> bool:
        """
        Display message on LED board
        
        Args:
            message: Text message to display
            scroll: Enable scrolling
            brightness: Brightness level (0-100)
            
        Returns:
            True if successful
        """
        if not self.is_connected:
            print(f"LED: {message}")  # Simulate by printing
            return True
        
        try:
            # Format command for LED display
            if scroll:
                command = self._format_scroll_command(message, brightness)
            else:
                command = self._format_static_command(message, brightness)
            
            # Send to LED
            self.serial_conn.write(command.encode())
            self.serial_conn.flush()
            
            time.sleep(0.1)  # Give time for processing
            
            return True
            
        except Exception as e:
            print(f"Error displaying message: {e}")
            return False
    
    def display_warning(self, animal_type: str) -> bool:
        """
        Display wildlife warning message
        
        Args:
            animal_type: Type of animal detected
            
        Returns:
            Success status
        """
        messages = [
            f"⚠ {animal_type.upper()} ON ROAD",
            "SLOW DOWN",
            "DRIVE CAREFULLY"
        ]
        
        success = True
        for msg in messages:
            if not self.display_message(msg, scroll=True):
                success = False
                time.sleep(0.5)
        
        return success
    
    def clear_display(self) -> bool:
        """
        Clear LED display
        
        Returns:
            Success status
        """
        if not self.is_connected:
            print("LED: Clear display")
            return True
        
        try:
            # Send clear command
            clear_cmd = b'\x1B\x40'  # ESC @ - Common clear command
            self.serial_conn.write(clear_cmd)
            return True
        except Exception as e:
            print(f"Error clearing display: {e}")
            return False
    
    def set_brightness(self, level: int) -> bool:
        """
        Set display brightness
        
        Args:
            level: Brightness level (0-100)
            
        Returns:
            Success status
        """
        if not self.is_connected:
            self.default_brightness = level
            print(f"LED: Brightness set to {level}%")
            return True
        
        try:
            # Format brightness command (varies by display model)
            brightness_byte = int(level * 2.55)  # Convert to 0-255
            cmd = f'\x1B\x42{chr(brightness_byte)}'
            self.serial_conn.write(cmd.encode())
            self.default_brightness = level
            return True
        except Exception as e:
            print(f"Error setting brightness: {e}")
            return False
    
    def test_display(self) -> bool:
        """
        Test LED display functionality
        
        Returns:
            Success status
        """
        test_messages = [
            "WILDLIFE DETECTION SYSTEM",
            "TEST MODE",
            "ALL SYSTEMS OPERATIONAL"
        ]
        
        print("Testing LED display...")
        
        for msg in test_messages:
            success = self.display_message(msg, scroll=True)
            if not success:
                return False
            time.sleep(2)
        
        self.clear_display()
        return True
    
    def _format_scroll_command(self, message: str, 
                               brightness: Optional[int]) -> bytes:
        """Format scroll text command for LED display"""
        if brightness is None:
            brightness = self.default_brightness
        
        # Common LED display protocol (adjust based on your hardware)
        # This is a generic format - may need customization
        command = f'\x1B\x53{message}\x0D'  # ESC S + message + CR
        return command.encode()
    
    def _format_static_command(self, message: str,
                               brightness: Optional[int]) -> bytes:
        """Format static text command for LED display"""
        if brightness is None:
            brightness = self.default_brightness
        
        command = f'\x1B\x54{message}\x0D'  # ESC T + message + CR
        return command.encode()
    
    def disconnect(self) -> None:
        """Disconnect from LED display"""
        if self.serial_conn and self.serial_conn.is_open:
            self.clear_display()
            self.serial_conn.close()
            self.is_connected = False
            print("LED Controller disconnected")
    
    def get_status(self) -> dict:
        """
        Get controller status
        
        Returns:
            Status dictionary
        """
        return {
            'enabled': self.enabled,
            'connected': self.is_connected,
            'port': self.port,
            'baud_rate': self.baud_rate,
            'brightness': self.default_brightness
        }


# Simulation mode for software-first approach
class LEDControllerSimulated(LEDController):
    """Simulated LED controller for testing without hardware"""
    
    def __init__(self):
        super().__init__()
        self.current_message = ""
        self.message_history = []
    
    def _connect(self) -> bool:
        """Simulate connection"""
        print("ℹ LED Controller in SIMULATED mode")
        self.is_connected = True
        return True
    
    def display_message(self, message: str, scroll: bool = True,
                       brightness: int = None) -> bool:
        """Simulate displaying message"""
        self.current_message = message
        self.message_history.append({
            'message': message,
            'scroll': scroll,
            'brightness': brightness,
            'timestamp': time.time()
        })
        
        print(f"📺 LED DISPLAY: {message}")
        return True
    
    def get_current_message(self) -> str:
        """Get currently displayed message"""
        return self.current_message
    
    def get_history(self, limit: int = 10) -> List[dict]:
        """Get message history"""
        return self.message_history[-limit:]


# Global instance
_led_controller = None


def get_led_controller(simulated: bool = True) -> LEDController:
    """
    Get or create LED controller instance
    
    Args:
        simulated: Use simulated controller
    """
    global _led_controller
    
    if _led_controller is None:
        if simulated:
            _led_controller = LEDControllerSimulated()
        else:
            _led_controller = LEDController()
    
    return _led_controller


if __name__ == '__main__':
    # Test LED controller
    led = get_led_controller(simulated=True)
    
    print("\nTesting LED Controller...")
    print(led.get_status())
    
    print("\nDisplaying test messages...")
    led.display_warning("DEER")
    time.sleep(2)
    led.display_message("WILDLIFE CROSSING ZONE")
    time.sleep(2)
    led.clear_display()
    
    print("\nTest complete!")
