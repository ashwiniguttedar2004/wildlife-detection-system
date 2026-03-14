"""
SMS Alert Service using Twilio API
Sends emergency alerts to registered phone numbers
"""

from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from datetime import datetime, timedelta
from typing import List, Optional
import threading
from config import Config


class SMSAlertService:
    """Handles SMS notifications via Twilio"""
    
    def __init__(self, account_sid: str = None, auth_token: str = None,
                 from_number: str = None, alert_numbers: List[str] = None):
        """
        Initialize SMS alert service
        
        Args:
            account_sid: Twilio Account SID
            auth_token: Twilio Auth Token
            from_number: Twilio phone number
            alert_numbers: List of phone numbers to alert
        """
        self.account_sid = account_sid or Config.TWILIO_ACCOUNT_SID
        self.auth_token = auth_token or Config.TWILIO_AUTH_TOKEN
        self.from_number = from_number or Config.TWILIO_PHONE_NUMBER
        self.alert_numbers = alert_numbers or Config.ALERT_PHONE_NUMBERS
        
        self.client = None
        self.is_configured = False
        self.last_alert_time = {}  # Track last alert per number
        self.alert_cooldown = timedelta(seconds=Config.ALERT_COOLDOWN_SECONDS)
        
        # Initialize Twilio client
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize Twilio client if credentials are available"""
        if self.account_sid and self.auth_token:
            try:
                self.client = Client(self.account_sid, self.auth_token)
                self.is_configured = True
                print("✓ SMS Alert Service initialized")
            except Exception as e:
                print(f"✗ Failed to initialize SMS service: {e}")
                self.is_configured = False
        else:
            print("⚠ SMS Alert Service not configured (missing credentials)")
    
    def send_alert(self, message: str, phone_numbers: List[str] = None,
                   urgent: bool = True) -> dict:
        """
        Send SMS alert to specified numbers
        
        Args:
            message: Alert message content
            phone_numbers: Override default alert numbers
            urgent: If True, bypass cooldown
            
        Returns:
            Dictionary with send status for each number
        """
        if not self.is_configured:
            return {'success': False, 'error': 'SMS service not configured'}
        
        if not phone_numbers:
            phone_numbers = self.alert_numbers
        
        if not phone_numbers:
            return {'success': False, 'error': 'No phone numbers provided'}
        
        results = {
            'success': True,
            'sent': [],
            'failed': [],
            'skipped': []
        }
        
        current_time = datetime.now()
        
        for number in phone_numbers:
            # Check cooldown unless urgent
            if not urgent and self._is_on_cooldown(number):
                results['skipped'].append({
                    'number': number,
                    'reason': 'Cooldown period'
                })
                continue
            
            try:
                # Send SMS
                message_obj = self.client.messages.create(
                    body=message,
                    from_=self.from_number,
                    to=number
                )
                
                results['sent'].append({
                    'number': number,
                    'message_sid': message_obj.sid,
                    'status': 'sent'
                })
                
                # Update last alert time
                self.last_alert_time[number] = current_time
                
            except TwilioRestException as e:
                results['failed'].append({
                    'number': number,
                    'error': str(e)
                })
                results['success'] = False
        
        return results
    
    def send_animal_alert(self, animal_type: str, confidence: float,
                         location: str = None) -> dict:
        """
        Send specialized animal detection alert
        
        Args:
            animal_type: Type of animal detected
            confidence: Detection confidence score
            location: Location description
            
        Returns:
            Send results
        """
        # Format message
        message = self._format_animal_alert_message(
            animal_type, confidence, location
        )
        
        # Send as urgent alert
        return self.send_alert(message, urgent=True)
    
    def _format_animal_alert_message(self, animal_type: str, confidence: float,
                                     location: str = None) -> str:
        """
        Format animal detection alert message
        
        Returns:
            Formatted message string
        """
        confidence_pct = int(confidence * 100)
        
        if location:
            message = (
                f"🚨 WILDLIFE ALERT 🚨\n"
                f"Animal Detected: {animal_type.upper()}\n"
                f"Confidence: {confidence_pct}%\n"
                f"Location: {location}\n"
                f"Time: {datetime.now().strftime('%H:%M:%S')}\n\n"
                f"Drive carefully! Slow down and watch for wildlife."
            )
        else:
            message = (
                f"🚨 WILDLIFE ALERT 🚨\n"
                f"Animal Detected: {animal_type.upper()}\n"
                f"Confidence: {confidence_pct}%\n"
                f"Time: {datetime.now().strftime('%H:%M:%S')}\n\n"
                f"Drive carefully! Slow down and watch for wildlife."
            )
        
        return message
    
    def _is_on_cooldown(self, phone_number: str) -> bool:
        """
        Check if phone number is on cooldown
        
        Args:
            phone_number: Phone number to check
            
        Returns:
            True if on cooldown, False otherwise
        """
        if phone_number not in self.last_alert_time:
            return False
        
        time_since_last = datetime.now() - self.last_alert_time[phone_number]
        return time_since_last < self.alert_cooldown
    
    def test_service(self, test_number: str = None) -> dict:
        """
        Send test SMS
        
        Args:
            test_number: Override number for testing
            
        Returns:
            Send result
        """
        if not self.is_configured:
            return {'success': False, 'error': 'Service not configured'}
        
        number = test_number or (self.alert_numbers[0] if self.alert_numbers else None)
        
        if not number:
            return {'success': False, 'error': 'No test number available'}
        
        message = (
            "✅ Wildlife Detection System - TEST\n"
            "This is a test alert. System is operational."
        )
        
        return self.send_alert(message, phone_numbers=[number])
    
    def get_status(self) -> dict:
        """
        Get service status
        
        Returns:
            Status dictionary
        """
        return {
            'configured': self.is_configured,
            'client_initialized': self.client is not None,
            'alert_numbers_count': len(self.alert_numbers),
            'cooldown_seconds': Config.ALERT_COOLDOWN_SECONDS,
            'max_alerts_per_hour': Config.MAX_ALERTS_PER_HOUR
        }


# Global instance
_sms_service = None


def get_sms_service() -> SMSAlertService:
    """Get or create SMS service instance"""
    global _sms_service
    if _sms_service is None:
        _sms_service = SMSAlertService()
    return _sms_service


if __name__ == '__main__':
    # Test SMS service
    sms = get_sms_service()
    
    print("\nTesting SMS Alert Service...")
    print(sms.get_status())
    
    if sms.is_configured:
        print("\nSending test message...")
        result = sms.test_service()
        print(result)
    else:
        print("\nSMS service not configured. Please update .env file with Twilio credentials.")
