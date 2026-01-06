import tkinter as tk
from tkinter import Frame, Label, Button, Canvas
from PIL import Image, ImageTk
import cv2
import numpy as np

class UIService:
    def __init__(self, controller):
        self.controller = controller
        self.root = tk.Tk()
        self.root.title("Premium Driver Safety System - FSM Modular")
        self.root.geometry("1400x850")
        self.root.configure(bg='#0a0a1a')
        
        self._setup_ui()
        
    def _setup_ui(self):
        import config
        
        # Header
        header = Frame(self.root, bg='#1a1a2e', height=80)
        header.pack(fill=tk.X)
        
        Label(header, text="🛡️ DRIVER SAFETY SYSTEM", font=('Orbitron', 24, 'bold'), 
              bg='#1a1a2e', fg='#3498db').pack(side=tk.LEFT, padx=20)
        
        self.status_pill = Label(header, text="SYSTEM READY", font=('Arial', 12, 'bold'),
                                 bg='#2ecc71', fg='white', padx=15, pady=5)
        self.status_pill.pack(side=tk.RIGHT, padx=20)

        # Content
        content = Frame(self.root, bg='#0a0a1a')
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left Panel - Detection
        left_panel = Frame(content, bg='#1a1a2e', width=700)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        self.cam_label = Label(left_panel, bg='black')
        self.cam_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Right Panel - Stats & Controls
        right_panel = Frame(content, bg='#1a1a2e', width=500)
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=10)
        
        # Gauge Canvas
        self.gauge_canvas = Canvas(right_panel, width=400, height=300, bg='#1a1a2e', highlightthickness=0)
        self.gauge_canvas.pack(pady=20)
        
        # Stats
        self.alc_label = Label(right_panel, text="Alcohol: 0", font=('Arial', 14), bg='#1a1a2e', fg='white')
        self.alc_label.pack()
        
        self.ear_label = Label(right_panel, text="EAR: 0.300", font=('Arial', 14), bg='#1a1a2e', fg='white')
        self.ear_label.pack()

        # Buttons
        btn_frame = Frame(right_panel, bg='#1a1a2e')
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=30, padx=20)
        
        Button(btn_frame, text="START ENGINE", command=lambda: self.controller.handle_input("START_BTN_PRESSED"),
               bg='#2ecc71', fg='white', font=('Arial', 12, 'bold'), height=2).pack(fill=tk.X, pady=5)
               
        Button(btn_frame, text="EMERGENCY STOP", command=lambda: self.controller.handle_input("EMERGENCY_STOP"),
               bg='#e74c3c', fg='white', font=('Arial', 12, 'bold'), height=2).pack(fill=tk.X, pady=5)
               
        Button(btn_frame, text="RESET SYSTEM", command=lambda: self.controller.handle_input("RESET_BTN"),
               bg='#3498db', fg='white', font=('Arial', 12, 'bold'), height=2).pack(fill=tk.X, pady=5)

    def update(self):
        # Update camera feed
        vision = self.controller.services.get('vision')
        if vision:
            frame = vision.get_display_frame()
            if frame is not None:
                # Basic conversion for display
                frame = cv2.resize(frame, (640, 480))
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb)
                imgtk = ImageTk.PhotoImage(image=img)
                self.cam_label.imgtk = imgtk
                self.cam_label.configure(image=imgtk)
            
            self.ear_label.config(text=f"EAR: {vision.last_ear:.3f} | State: {vision.eye_state}")

        # Update status pill
        state = self.controller.state
        self.status_pill.config(text=state.name)
        
        # Update Alcohol
        hw = self.controller.services.get('hardware')
        if hw:
            self.alc_label.config(text=f"Alcohol Level: {hw.alcohol_level}")

        self.root.after(33, self.update)

    def start(self):
        self.update()
        self.root.mainloop()
