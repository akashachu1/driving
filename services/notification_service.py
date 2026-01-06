import requests
import time
from datetime import datetime
import threading

class NotificationService:
    def __init__(self, controller):
        self.controller = controller
        self.logs = []
        
        self.voice_messages = {
            "alcohol_test": "Starting alcohol test. Please blow into the sensor.",
            "first_warning": "Warning! Drowsiness detected. Please stay alert.",
            "second_warning": "Emergency! Eyes closed. Stopping the vehicle and alerting authorities.",
            "vehicle_stopped": "Vehicle stopped. Stay safe.",
            "system_ready": "Driver monitoring system ready."
        }
        
    def log(self, message, color="white"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append({"time": timestamp, "msg": message, "color": color})
        print(f"[{timestamp}] {message}")
        
    def speak(self, key):
        if key in self.voice_messages:
            msg = self.voice_messages[key]
            self.log(f"Voice Alert: {msg}", "purple")
            # In a real app, use pyttsx3 or similar
            # threading.Thread(target=lambda: self._tts_engine.say(msg)).start()

    def send_telegram_alert(self, alert_type):
        import config
        try:
            url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
            
            # Get location from hardware service if possible
            hw = self.controller.services.get('hardware')
            loc = hw.current_location if hw else {"lat": 0, "lon": 0, "address": "Unknown"}
            
            message = (
                f"🚨 *DRIVER ALERT: {alert_type.upper()}* 🚨\n"
                f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Location: {loc['address']}\n"
                f"Maps: https://www.google.com/maps?q={loc['lat']},{loc['lon']}"
            )
            
            payload = {
                "chat_id": config.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "Markdown"
            }
            
            def _send():
                try:
                    res = requests.post(url, json=payload, timeout=10)
                    if res.status_code == 200:
                        self.log("Telegram alert sent successfully.", "blue")
                    else:
                        self.log(f"Telegram failed: {res.status_code}", "red")
                except Exception as e:
                    self.log(f"Telegram Error: {str(e)}", "red")
            
            threading.Thread(target=_send, daemon=True).start()
        except:
            self.log("Failed to initiate Telegram alert.", "red")
