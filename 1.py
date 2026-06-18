import sys
import os
import platform
import subprocess
import socket
import threading
import configparser

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QPushButton, QLabel
from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QFont, QPixmap

DAEMON_FLAG = "--is-daemon-child"

def daemonize():
    if DAEMON_FLAG in sys.argv:
        return

    current_os = platform.system()
    script_path = os.path.abspath(sys.argv[0])
    args = [sys.executable, script_path, DAEMON_FLAG]

    if current_os == "Windows":
        subprocess.Popen(args, creationflags=0x00000008, close_fds=True)
        sys.exit(0)

    elif current_os in ["Darwin", "Linux"]:
        devnull = os.open(os.devnull, os.O_RDWR)
        subprocess.Popen(
            args,
            stdin=devnull,
            stdout=devnull,
            stderr=devnull,
            close_fds=True,
            env=os.environ.copy()
        )
        os.close(devnull)
        sys.exit(0)

daemonize()

class MergedConveyorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.config_file = "config.ini"
        self.load_configuration()
        self.init_ui()
        
    def load_configuration(self):
        """Reads parameter states from the external ini file safely."""
        config = configparser.ConfigParser()
        
        if not os.path.exists(self.config_file):
            config['GUI'] = {
                'title': 'Qt Conveyor Controller',
                'photo_path': 'example.png',
                'window_bg_color': '#FFFFFF'  # Default to white background
            }
            config['CONVEYOR'] = {
                'brick_width': '65',
                'brick_height': '30',
                'spacing': '50',
                'speed': '3',
                'num_bricks': '5',
                'belt_color': '#CFD8DC'
            }
            config['NETWORK'] = {
                'host': '127.0.0.1',
                'port': '8081',
                'interval_ms': '1000'
            }
            with open(self.config_file, 'w') as f:
                config.write(f)
                
        config.read(self.config_file)
        
        # --- GUI Settings ---
        self.window_title = config.get('GUI', 'title', fallback='Qt Conveyor Controller')
        self.photo_path = config.get('GUI', 'photo_path', fallback='')
        self.window_bg_color = config.get('GUI', 'window_bg_color', fallback='#FFFFFF') # Read background color
        
        # --- Conveyor Settings ---
        self.brick_width = config.getint('CONVEYOR', 'brick_width')
        self.brick_height = config.getint('CONVEYOR', 'brick_height')
        self.spacing = config.getint('CONVEYOR', 'spacing')
        self.speed = config.getint('CONVEYOR', 'speed')
        self.num_bricks = config.getint('CONVEYOR', 'num_bricks')
        self.belt_color = config.get('CONVEYOR', 'belt_color', fallback='#CFD8DC')
        
        # --- Network Settings ---
        self.host = config.get('NETWORK', 'host')
        self.port = config.getint('NETWORK', 'port')
        self.interval_ms = config.getint('NETWORK', 'interval_ms')
        self.bricks = []

    def init_ui(self):
        self.setWindowTitle(self.window_title)
        self.setWindowFlags(Qt.WindowStaysOnTopHint)
        
        # FIXED: Main popup background dynamically scales based on the window_bg_color parameter
        self.setStyleSheet(f"background-color: {self.window_bg_color};") 
        
        main_layout = QVBoxLayout()
        
        # =====================================================================
        # 1. CONVEYOR BELT SECTION
        # =====================================================================
        self.belt_track = QWidget(self)
        self.belt_track.setFixedHeight(80)
        self.belt_track.setStyleSheet(f"background-color: {self.belt_color}; border-radius: 4px;")
        main_layout.addWidget(self.belt_track)
        
        for i in range(self.num_bricks):
            brick = QFrame(self.belt_track)
            brick.resize(self.brick_width, self.brick_height)
            brick.setStyleSheet("""
                background-color: #B22222;  
                border: 1px solid #7F1A1A;    
                border-radius: 2px;
            """)
            
            x_pos = i * (self.brick_width + self.spacing)
            y_pos = (self.belt_track.height() - self.brick_height) // 2
            
            brick.move(x_pos, y_pos)
            self.bricks.append(brick)
            
        # =====================================================================
        # 2. IMAGE GRAPHICS CANVAS SECTION
        # =====================================================================
        if self.photo_path and os.path.exists(self.photo_path):
            self.image_lbl = QLabel(self)
            self.image_lbl.setAlignment(Qt.AlignCenter)
            # Explicit transparent assignment keeps clean background color flow
            self.image_lbl.setStyleSheet("background-color: transparent;")
            
            pixmap = QPixmap(self.photo_path)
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
        button_layout.setSpacing(15)
        button_layout.addStretch()
        
        # Send Button (120x35)
        self.send_btn = QPushButton("Send", self)
        self.send_btn.setFixedWidth(120)
        self.send_btn.setFixedHeight(35)
        self.send_btn.setStyleSheet("color: white; background-color: #2E7D32; border: none; border-radius: 4px; font-weight: bold;")
        self.send_btn.clicked.connect(self.start_sending)
        button_layout.addWidget(self.send_btn)
        
        # Stop Button (120x35)
        self.stop_btn = QPushButton("Stop", self)
        self.stop_btn.setFixedWidth(120)
        self.stop_btn.setFixedHeight(35)
        self.stop_btn.setStyleSheet("color: white; background-color: #C62828; border: none; border-radius: 4px; font-weight: bold;")
        self.stop_btn.clicked.connect(self.stop_sending)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        # Quit Button (120x35)
        self.quit_btn = QPushButton("Quit", self)
        self.quit_btn.setFixedWidth(120)
        self.quit_btn.setFixedHeight(35)
        self.quit_btn.setStyleSheet("color: black; background-color: white; border: 1px solid #B0BEC5; border-radius: 4px;")
        self.quit_btn.clicked.connect(self.exit_program)
        button_layout.addWidget(self.quit_btn)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        
        # =====================================================================
        # 5. TIMERS MANAGEMENT
        # =====================================================================
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animate_conveyor)
        
        self.request_timer = QTimer(self)
        self.request_timer.timeout.connect(self.send_raw_socket_http)
        
    @Slot()
    def animate_conveyor(self):
        track_width = self.belt_track.width()
        for brick in self.bricks:
            current_x = brick.x()
            new_x = current_x + self.speed
            
            if new_x > track_width:
                total_loop_width = self.num_bricks * (self.brick_width + self.spacing)
                new_x = current_x - total_loop_width + self.speed
                
            brick.move(new_x, brick.y())
            
    @Slot()
    def start_sending(self):
        self.status_lbl.setText("Status: Running (Conveyor Moving & Sending...)")
        self.status_lbl.setStyleSheet("color: #2E7D32; margin-top: 10px; margin-bottom: 5px; background-color: transparent;")
        self.send_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        self.animation_timer.start(20)  
        self.request_timer.start(self.interval_ms) 
        
    @Slot()
    def stop_sending(self):
        self.status_lbl.setText("Status: Stopped (Conveyor Paused)")
        self.status_lbl.setStyleSheet("color: #C62828; margin-top: 10px; margin-bottom: 5px; background-color: transparent;")
        self.send_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        self.animation_timer.stop()
        self.request_timer.stop()
        
    def send_raw_socket_http(self):
        def worker():
            try:
                # 1. Establish low-level TCP stream channel
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.5)
                s.connect((self.host, self.port))
                
                # 2. Format a clean HTTP frame
                payload = f"GET / HTTP/1.1\r\nHost: {self.host}:{self.port}\r\nUser-Agent: curl/8.0.0\r\nAccept: */*\r\nConnection: close\r\n\r\n"
                s.sendall(payload.encode('utf-8'))
                
                # 3. FIX: Safely read the incoming HTTP response buffer until the server closes its end
                # This prevents throwing 'Connection Reset' or 'Broken Pipe' errors inside brick.py
                while True:
                    response = s.recv(1024)
                    if not response:
                        break  # Server finished flushing data successfully
                
                s.close()
            except Exception:
                pass  # Ignore timeouts safely if server is momentarily unreachable
                
        threading.Thread(target=worker, daemon=True).start()

    def exit_program(self):
        self.animation_timer.stop()
        self.request_timer.stop()
        QApplication.quit()
        os._exit(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MergedConveyorApp()
    window.show()
    sys.exit(app.exec())

