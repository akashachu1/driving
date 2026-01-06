import enum
import time
from datetime import datetime
import threading

class SystemState(enum.Enum):
    BOOTING = 0
    STANDBY = 1
    ALC_CHECK = 2
    ACTIVE = 3
    WARN_1 = 4
    WARN_2 = 5
    EMERGENCY = 6
    FAULT = 7

class StateController:
    def __init__(self, services):
        self.state = SystemState.BOOTING
        self.services = services  # Dictionary of shared services
        self.lock = threading.Lock()
        self.warning_count = 0
        self.last_state_change = time.time()
        self.running = True
        
    def transition_to(self, new_state):
        with self.lock:
            if self.state == new_state:
                return
            
            old_state = self.state
            self.state = new_state
            self.last_state_change = time.time()
            
            print(f"🔄 FSM: {old_state.name} -> {new_state.name}")
            
            # State Entry Logic
            self._on_enter_state(new_state)
            
    def _on_enter_state(self, state):
        if state == SystemState.STANDBY:
            self.services['hardware'].send_command("ENGINE:OFF")
            self.services['hardware'].send_command("BUZZER:OFF")
            self.warning_count = 0
            
        elif state == SystemState.ALC_CHECK:
            self.services['notification'].speak("alcohol_test")
            # Logic handled by sequential check in alcohol service or here
            
        elif state == SystemState.ACTIVE:
            self.services['hardware'].send_command("ENGINE:ON")
            self.services['notification'].log("Safety monitoring active.", "green")
            
        elif state == SystemState.WARN_1:
            self.warning_count = 1
            self.services['hardware'].send_command("BUZZER:ON")
            self.services['notification'].speak("first_warning")
            # Set a timer to move back to ACTIVE or transition to WARN_2
            threading.Timer(2.0, self._check_warn_1_timeout).start()
            
        elif state == SystemState.WARN_2:
            self.warning_count = 2
            self.services['hardware'].trigger_safety_shutdown()
            self.services['notification'].send_telegram_alert("sleep_detected")
            self.services['notification'].speak("second_warning")
            
        elif state == SystemState.EMERGENCY:
            self.services['hardware'].send_command("EMERGENCY_STOP")
            self.services['notification'].speak("vehicle_stopped")

        elif state == SystemState.FAULT:
            self.services['notification'].log("SYSTEM FAULT DETECTED! Restarting services...", "red")
            self.recover_from_fault()

    def recover_from_fault(self):
        """Logic to attempt system recovery"""
        try:
            # Attempt to reset hardware and vision
            self.services['hardware'].send_command("RESET")
            # Wait a bit and go back to STANDBY
            threading.Timer(5.0, lambda: self.transition_to(SystemState.STANDBY)).start()
        except:
            print("CRITICAL: Failed to recover from fault.")

    def _check_warn_1_timeout(self):
        if self.state == SystemState.WARN_1:
            self.services['hardware'].send_command("BUZZER:OFF")
            # Stay in a 'monitoring' mode but count the warning
            # The vision service will transition us to WARN_2 if closure persists
            # or back to ACTIVE if eyes open.
        
    def update(self):
        """Main FSM logic loop for periodic checks"""
        # Watchdog logic can be added here
        pass

    def handle_error(self, error_msg):
        self.services['notification'].log(f"Error: {error_msg}", "red")
        self.transition_to(SystemState.FAULT)
        
    def handle_input(self, event_type, data=None):
        """Unified event entry point"""
        if self.state == SystemState.BOOTING:
            return

        if event_type == "START_BTN_PRESSED":
            if self.state == SystemState.STANDBY:
                self.transition_to(SystemState.ALC_CHECK)
        
        elif event_type == "ALC_LEVEL":
            if self.state == SystemState.ALC_CHECK:
                import config
                if data < config.ALCOHOL_THRESHOLD:
                    self.transition_to(SystemState.ACTIVE)
                else:
                    self.services['notification'].log("Alcohol test failed!", "red")
                    self.transition_to(SystemState.STANDBY)
                    
        elif event_type == "EYE_CLOSURE":
            duration = data # duration in seconds
            if self.state == SystemState.ACTIVE and duration > 3.0:
                self.transition_to(SystemState.WARN_1)
            elif self.state == SystemState.WARN_1 and duration > 5.0:
                self.transition_to(SystemState.WARN_2)
            elif (self.state == SystemState.WARN_1 or self.state == SystemState.ACTIVE) and self.warning_count == 1 and duration > 3.0:
                 # If we already had one warning and they close eyes again
                 self.transition_to(SystemState.WARN_2)

        elif event_type == "EMERGENCY_STOP":
            self.transition_to(SystemState.EMERGENCY)

        elif event_type == "RESET_BTN":
            self.transition_to(SystemState.STANDBY)
