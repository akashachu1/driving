import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.state_controller import StateController, SystemState
from services.vision_service import VisionService
from services.hardware_service import HardwareService
from services.notification_service import NotificationService
from ui.dashboard import UIService

class DriverMonitoringApp:
    def __init__(self):
        # 1. Initialize empty services dict
        self.services = {}
        
        # 2. Instantiate services (they need a reference to the controller eventually)
        # Note: We pass the services dict so they can interact
        self.controller = StateController(self.services)
        
        self.services['vision'] = VisionService(self.controller)
        self.services['hardware'] = HardwareService(self.controller)
        self.services['notification'] = NotificationService(self.controller)
        self.services['ui'] = UIService(self.controller)
        
    def start(self):
        print("🚀 Starting Driver Safety System...")
        
        # Start backend services
        self.services['vision'].start()
        self.services['hardware'].start()
        
        self.controller.transition_to(SystemState.STANDBY)
        
        # Start UI (blocks main thread)
        self.services['ui'].start()

if __name__ == "__main__":
    app = DriverMonitoringApp()
    app.start()
