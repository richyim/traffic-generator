import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QApplication
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QFont, QPixmap

from lib.config_manager import AppConfig
from lib.conveyor_track import ConveyorTrack
from lib.network_worker import NetworkWorker
from lib.debug_server import DebugServer

class MergedConveyorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.cfg = AppConfig()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(self.cfg.window_title)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        self.setStyleSheet(f"background-color: {self.cfg.window_bg_color};") 
        
        # Enforce window dimension properties parsed from config.ini
        self.setMinimumSize(self.cfg.window_width, self.cfg.window_height)
        self.resize(self.cfg.window_width, self.cfg.window_height)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Load external Qt Style Sheet (.qss) safely for bricks and control states
        qss_content = ""
        if self.cfg.style_path and os.path.exists(self.cfg.style_path):
            try:
                with open(self.cfg.style_path, "r", encoding="utf-8") as f:
                    qss_content = f.read()
            except Exception:
                qss_content = ""

        # =====================================================================
        # 1. CONVEYOR BELT SECTION
        # =====================================================================
        self.track_widget = ConveyorTrack(self, self.cfg, qss_content)
        main_layout.addWidget(self.track_widget)
        
        # =====================================================================
        # 2. IMAGE GRAPHICS CANVAS SECTION
        # =====================================================================
        if self.cfg.photo_path and os.path.exists(self.cfg.photo_path):
            self.image_lbl = QLabel(self)
            self.image_lbl.setAlignment(Qt.AlignCenter)
            self.image_lbl.setStyleSheet("background-color: transparent;")
            
            pixmap = QPixmap(self.cfg.photo_path)
            scaled_pixmap = pixmap.scaledToHeight(100, Qt.SmoothTransformation)
            self.image_lbl.setPixmap(scaled_pixmap)
            
            main_layout.addWidget(self.image_lbl)
            
        # =====================================================================
        # 3. STATUS DISPLAY LABEL SECTION
        # =====================================================================
        self.status_lbl = QLabel("Status: Idle (Conveyor Stopped)", self)
        self.status_lbl.setAlignment(Qt.AlignCenter)
        self.status_lbl.setFont(QFont("Arial", 13, QFont.Bold))
        self.status_lbl.setStyleSheet("color: #555555; margin-top: 10px; margin-bottom: 5px; background-color: transparent;")
        main_layout.addWidget(self.status_lbl)
        
        # =====================================================================
        # 4. CONTROL BUTTON SECTION
        # =====================================================================
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20) 
        button_layout.addStretch()
        
        # Circular Forward Button (▶) - Dark Green Theme Map
        self.send_btn = QPushButton("▶", self)
        self.send_btn.setObjectName("send_btn") 
        self.send_btn.setFixedWidth(45)
        self.send_btn.setFixedHeight(45)
        self.send_btn.clicked.connect(self.start_sending)
        button_layout.addWidget(self.send_btn)
        
        # Circular Pause Button (▮▮) - Dark Yellow Theme Map
        self.stop_btn = QPushButton("▮▮", self)
        self.stop_btn.setObjectName("stop_btn") 
        self.stop_btn.setFixedWidth(45)
        self.stop_btn.setFixedHeight(45)
        self.stop_btn.clicked.connect(self.stop_sending)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        # Circular Quit Button with Power Icon (⏻) and no words - Red Theme Map
        self.quit_btn = QPushButton("⏻", self)
        self.quit_btn.setObjectName("quit_btn") 
        self.quit_btn.setFixedWidth(45)
        self.quit_btn.setFixedHeight(45)
        self.quit_btn.clicked.connect(self.exit_program)
        button_layout.addWidget(self.quit_btn)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        self.setLayout(main_layout)
        
        # Explicit QSS layout binding injection
        if qss_content:
            self.send_btn.setStyleSheet(qss_content)
            self.stop_btn.setStyleSheet(qss_content)
            self.quit_btn.setStyleSheet(qss_content)
        
        # =====================================================================
        # 5. TIMERS & SUB-SERVER NETWORKS INFRASTRUCTURE
        # =====================================================================
        # Instantiate modular traffic worker engine and pass dynamic parameters configuration
        self.net_worker = NetworkWorker(self.cfg)
        
        # Boot up the non-blocking background debug listener sub-server on port 5001
        self.debug_server = DebugServer(self.cfg)
        self.debug_server.start()
        
        # Configure layout conveyor animation loops
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.track_widget.step_animation)
        
        # Connect the traffic request interval timer loop to external modular workers 
        self.request_timer = QTimer(self)
        self.request_timer.timeout.connect(self.net_worker.dispatch_http_request)
        
    @Slot()
    def start_sending(self):
        self.status_lbl.setText("Status: Running (Conveyor Moving & Sending...)")
        self.status_lbl.setStyleSheet("color: #1B5E20; margin-top: 10px; margin-bottom: 5px; background-color: transparent;")
        self.send_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        self.animation_timer.start(20)  
        self.request_timer.start(self.cfg.interval_ms) 
        
    @Slot()
    def stop_sending(self):
        self.status_lbl.setText("Status: Stopped (Conveyor Paused)")
        self.status_lbl.setStyleSheet("color: #C62828; margin-top: 10px; margin-bottom: 5px; background-color: transparent;")
        self.send_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        self.animation_timer.stop()
        self.request_timer.stop()
        
    def exit_program(self):
        self.animation_timer.stop()
        self.request_timer.stop()
        # Cleanly shutdown sockets and dismantle background sub-servers on termination
        self.debug_server.stop()
        QApplication.quit()
        os._exit(0)

