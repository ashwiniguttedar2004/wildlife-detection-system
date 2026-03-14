"""
Audio Alert System
Provides audio warnings through speakers/buzzers
"""

import winsound
import threading
import time
from typing import Optional
from datetime import datetime
from config import Config


class AudioAlertService:
    """Handles audio alerts and warnings"""
    
    def __init__(self, volume: float = None):
        """
        Initialize audio alert service
        
        Args:
            volume: Volume level (0.0 - 1.0)
        """
        self.volume = volume if volume is not None else Config.AUDIO_VOLUME
        self.enabled = Config.AUDIO_ENABLED
        
        # Sound settings
        self.default_frequency = 800  # Hz
        self.default_duration = 500  # ms
        
        # Alert patterns
        self.alert_patterns = {
            'warning': [(800, 500), (800, 500), (1000, 1000)],
            'urgent': [(1000, 300), (1000, 300), (1000, 300), (1200, 1000)],
            'critical': [(1200, 200), (1200, 200), (1200, 200), 
                        (1200, 200), (1500, 1000)]
        }
        
        # Text-to-speech messages
        self.tts_messages = {
            'deer': "Warning! Deer detected on the road",
            'cow': "Caution! Cow on the road",
            'elephant': "Danger! Elephant crossing",
            'bear': "Warning! Bear detected",
            'default': "Wildlife detected! Drive carefully"
        }
        
        print("✓ Audio Alert Service initialized")
    
    def play_alert(self, alert_type: str = 'warning') -> bool:
        """
        Play alert sound pattern
        
        Args:
            alert_type: Type of alert (warning, urgent, critical)
            
        Returns:
            True if successful
        """
        if not self.enabled:
            print(f"🔊 Audio Alert ({alert_type}): [DISABLED]")
            return True
        
        try:
            pattern = self.alert_patterns.get(alert_type, self.alert_patterns['warning'])
            
            # Play pattern in background thread
            thread = threading.Thread(
                target=self._play_pattern,
                args=(pattern,),
                daemon=True
            )
            thread.start()
            
            print(f"🔊 Audio Alert: {alert_type}")
            return True
            
        except Exception as e:
            print(f"Error playing alert: {e}")
            return False
    
    def _play_pattern(self, pattern: list) -> None:
        """
        Play frequency/duration pattern
        
        Args:
            pattern: List of (frequency, duration) tuples
        """
        for freq, duration in pattern:
            try:
                winsound.Beep(freq, duration)
                time.sleep(duration / 1000.0 * 0.1)  # Small pause between beeps
            except Exception as e:
                print(f"Error playing tone: {e}")
    
    def play_beep(self, frequency: int = None, duration: int = None) -> bool:
        """
        Play single beep
        
        Args:
            frequency: Frequency in Hz
            duration: Duration in ms
            
        Returns:
            Success status
        """
        if not self.enabled:
            return True
        
        freq = frequency or self.default_frequency
        dur = duration or self.default_duration
        
        try:
            thread = threading.Thread(
                target=winsound.Beep,
                args=(freq, dur),
                daemon=True
            )
            thread.start()
            return True
        except Exception as e:
            print(f"Error playing beep: {e}")
            return False
    
    def speak_message(self, message: str) -> bool:
        """
        Use text-to-speech to announce message
        
        Args:
            message: Text to speak
            
        Returns:
            Success status
        """
        if not self.enabled:
            print(f"🔊 TTS: {message} [DISABLED]")
            return True
        
        try:
            # Use Windows SAPI
            import win32com.client
            
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            speaker.Volume = int(self.volume * 100)
            speaker.Rate = 0  # Normal speed
            
            # Speak in background thread
            thread = threading.Thread(
                target=speaker.Speak,
                args=(message,),
                daemon=True
            )
            thread.start()
            
            print(f"🔊 TTS: {message}")
            return True
            
        except ImportError:
            print("⚠ TTS not available (requires pywin32)")
            return False
        
        except Exception as e:
            print(f"Error in TTS: {e}")
            return False
    
    def announce_animal(self, animal_type: str, confidence: float) -> bool:
        """
        Annimate animal detection with audio
        
        Args:
            animal_type: Type of animal
            confidence: Detection confidence
            
        Returns:
            Success status
        """
        # Get TTS message
        message = self.tts_messages.get(
            animal_type.lower(),
            self.tts_messages['default']
        )
        
        # Add confidence info
        confidence_pct = int(confidence * 100)
        full_message = f"{message}. Confidence {confidence_pct} percent"
        
        # Play warning sound first
        self.play_alert('warning')
        
        # Speak message
        time.sleep(0.5)  # Delay before speaking
        return self.speak_message(full_message)
    
    def test_audio(self) -> bool:
        """
        Test audio system
        
        Returns:
            Success status
        """
        print("\nTesting Audio Alert System...")
        
        # Test beep
        print("Playing test beep...")
        success = self.play_beep(1000, 500)
        time.sleep(0.6)
        
        # Test alert pattern
        print("Playing warning pattern...")
        success &= self.play_alert('warning')
        time.sleep(2)
        
        # Test TTS
        print("Testing text-to-speech...")
        success &= self.speak_message("Wildlife detection system audio test successful")
        time.sleep(3)
        
        return success
    
    def get_status(self) -> dict:
        """
        Get audio service status
        
        Returns:
            Status dictionary
        """
        return {
            'enabled': self.enabled,
            'volume': self.volume,
            'default_frequency': self.default_frequency,
            'default_duration': self.default_duration
        }


# Global instance
_audio_service = None


def get_audio_service() -> AudioAlertService:
    """Get or create audio service instance"""
    global _audio_service
    if _audio_service is None:
        _audio_service = AudioAlertService()
    return _audio_service


if __name__ == '__main__':
    # Test audio service
    audio = get_audio_service()
    
    print("\nAudio Alert Service Status:")
    print(audio.get_status())
    
    print("\nRunning audio tests...")
    audio.test_audio()
    
    print("\nTest complete!")
