import serial
import serial.tools.list_ports
import threading
import time
import queue

class HardwareService:
    def __init__(self, controller):
        self.controller = controller
        self.esp_serial = None
        self.gps_serial = None
        self.running = False
        self.command_queue = queue.Queue()
        
        self.current_location = {
            "lat": 0.0, "lon": 0.0, "speed": 0.0, "address": "Scanning..."
        }
        self.alcohol_level = 0
        
    def start(self):
        self.running = True
        self._auto_connect()
        threading.Thread(target=self._process_commands, daemon=True).start()
        threading.Thread(target=self._read_serial, daemon=True).start()
        
    def _auto_connect(self):
        import config
        ports = serial.tools.list_ports.comports()
        for port in ports:
            # Simple heuristic for ESP32 and GPS
            desc = port.description.upper()
            if any(k in desc for k in ["USB", "CP210", "CH340"]):
                try:
                    ser = serial.Serial(port.device, config.ESP32_BAUDRATE, timeout=0.1)
                    self.esp_serial = ser
                    print(f"HardwareService: Connected ESP32 on {port.device}")
                except:
                    pass
            
            if "GPS" in desc or port.device == config.DEFAULT_GPS_PORT:
                try:
                    ser = serial.Serial(port.device, config.GPS_BAUDRATE, timeout=1)
                    self.gps_serial = ser
                    print(f"HardwareService: Connected GPS on {port.device}")
                except:
                    pass

    def send_command(self, cmd):
        self.command_queue.put(cmd)
        
    def _process_commands(self):
        while self.running:
            try:
                cmd = self.command_queue.get(timeout=0.1)
                if self.esp_serial and self.esp_serial.is_open:
                    self.esp_serial.write(f"{cmd}\n".encode())
                print(f"HW Command: {cmd}")
            except queue.Empty:
                continue

    def _read_serial(self):
        while self.running:
            if self.esp_serial and self.esp_serial.in_waiting:
                data = self.esp_serial.readline().decode('utf-8', errors='ignore').strip()
                if data.startswith("ALC:"):
                    try:
                        val = int(data.split(":")[1])
                        self.alcohol_level = val
                        self.controller.handle_input("ALC_LEVEL", val)
                    except:
                        pass
            
            # Simulated GPS for now or actual parse
            if self.gps_serial and self.gps_serial.in_waiting:
                # NMEA Parsing logic would go here
                pass
            
            time.sleep(0.01)

    def trigger_safety_shutdown(self):
        def gradual_stop():
            for s in range(100, -1, -10):
                self.send_command(f"SPEED:{s}")
                time.sleep(0.3)
            self.send_command("ENGINE:OFF")
            self.send_command("BUZZER:ON")
            time.sleep(2)
            self.send_command("BUZZER:OFF")
            
        threading.Thread(target=gradual_stop, daemon=True).start()
