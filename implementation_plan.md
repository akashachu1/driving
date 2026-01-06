# Implementation Plan - Driver Safety System (FSM Architecture)

## 1. Core Architecture
The system will be rebuilt using a **Finite State Machine (FSM)** pattern. Each component will be a dedicated service that communicates via a central controller.

### States:
- `BOOTING`: Initializing hardware and software services.
- `STBY` (Standby): System ready, engine off.
- `ALC_CHK` (Alcohol Check): Active alcohol testing sequence.
- `ACTIVE` (Driving): Full camera and sensor monitoring.
- `WARN_1`: First drowsiness warning (Buzzer only).
- `WARN_2`: Second drowsiness warning (Shutdown + Telegram).
- `EMERGENCY`: Manual override or permanent stop state.
- `FAULT`: Recovery state if a service fails.

## 2. Service Definitions
- **HardwareService**: Manages Serial communication with ESP32 and GPS.
- **VisionService**: Handles MediaPipe face mesh and Eye Aspect Ratio (EAR) calculation.
- **NotificationService**: Manages Telegram API and Voice Alerts.
- **ControlService**: The core FSM that processes inputs and transitions states.
- **UIService**: Tkinter-based dashboard for visualization.

## 3. Communication Pattern
Services will use a **Pub/Sub** or **Callback** mechanism to update the central FSM. The FSM will then command other services based on state transitions.

## 4. Technology Stack
- **Python 3.10+**
- **MediaPipe**: For robust face mesh/eye tracking.
- **OpenCV**: Camera feed processing.
- **Tkinter**: GUI.
- **PySerial**: Hardware communication.
- **Requests**: Telegram integration.
- **Folium/Geocoder**: Maps and location data.

## 5. Directory Structure
```
/driver_monitoring
├── main.py
├── config.py
├── services/
│   ├── __init__.py
│   ├── vision_service.py
│   ├── hardware_service.py
│   ├── notification_service.py
│   └── state_controller.py
└── ui/
    ├── __init__.py
    ├── dashboard.py
    └── components/
```
