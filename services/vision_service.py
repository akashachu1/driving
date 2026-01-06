import cv2
import mediapipe as mp
import numpy as np
import threading
import time
import queue

class VisionService:
    def __init__(self, controller):
        self.controller = controller
        self.running = False
        self.cap = None
        self.zoom = 1.0
        
        # MediaPipe Setup
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.eye_closed_frames = 0
        self.ear_history = []
        self.current_frame = None
        self.eye_state = "SEARCHING"
        self.last_ear = 0.3
        
    def start(self):
        self.running = True
        threading.Thread(target=self._camera_loop, daemon=True).start()
        
    def stop(self):
        self.running = False
        if self.cap:
            self.cap.release()
            
    def _camera_loop(self):
        # Try finding a camera
        for i in range(4):
            self.cap = cv2.VideoCapture(i)
            if self.cap.isOpened():
                break
        
        if not self.cap or not self.cap.isOpened():
            print("VisionService: No camera found. Running in simulation mode.")
            self._simulation_loop()
            return

        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                continue
            
            frame = cv2.flip(frame, 1)
            processed_frame, ear, state = self.process_frame(frame)
            
            self.current_frame = processed_frame
            self.last_ear = ear
            self.eye_state = state
            
            # Send data to controller
            if state in ["CLOSED", "BLINKING"]:
                self.eye_closed_frames += 1
                duration = self.eye_closed_frames / 30.0 # Assuming 30fps
                self.controller.handle_input("EYE_CLOSURE", duration)
            else:
                self.eye_closed_frames = 0
                
            time.sleep(0.01)

    def process_frame(self, frame):
        import config
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        ear = 0.3
        state = "OPEN"
        
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                ear = self._calculate_ear(face_landmarks.landmark, frame.shape)
                
                if ear < config.BLINK_THRESHOLD:
                    state = "BLINKING"
                elif ear < config.EYE_CLOSED_THRESHOLD:
                    state = "CLOSED"
                else:
                    state = "OPEN"
                    
                # Drawing logic can be added here or in UI
        else:
            state = "NO FACE"
            
        return frame, ear, state

    def _calculate_ear(self, landmarks, shape):
        # Simplified EAR logic from original code
        try:
            h, w = shape[:2]
            def get_pt(idx):
                return np.array([landmarks[idx].x * w, landmarks[idx].y * h])
            
            # Left eye
            l_hor = np.linalg.norm(get_pt(33) - get_pt(133))
            l_ver = np.linalg.norm(get_pt(159) - get_pt(145))
            
            # Right eye
            r_hor = np.linalg.norm(get_pt(362) - get_pt(263))
            r_ver = np.linalg.norm(get_pt(386) - get_pt(374))
            
            l_ear = (l_ver * 2.0) / (l_hor + 1e-6)
            r_ear = (r_ver * 2.0) / (r_hor + 1e-6)
            
            return (l_ear + r_ear) / 2.0
        except:
            return 0.3

    def _simulation_loop(self):
        # Simulate eye states for testing when no camera is present
        while self.running:
            # Randomly simulate some open state
            self.eye_state = "OPEN"
            self.last_ear = 0.3
            time.sleep(1)
            
    def get_display_frame(self):
        return self.current_frame
