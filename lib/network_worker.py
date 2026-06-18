import socket
import threading

class NetworkWorker:
    def __init__(self, config_obj):
        # Pass the full config object reference instead of just static parameters
        self.cfg = config_obj

    def dispatch_http_request(self):
        def worker():
            # Check the runtime live state of the debug flag before triggering the traffic
            if self.cfg.debug:
                # Debug is ON (True) -> Stop/skip triggering the HTTP GET request
                return

            try:
                # Debug is OFF (False) -> Proceed with normal HTTP GET traffic generation
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.5)
                s.connect((self.cfg.host, self.cfg.port))
                
                payload = f"GET / HTTP/1.1\r\nHost: {self.cfg.host}:{self.cfg.port}\r\nUser-Agent: curl/8.0.0\r\nAccept: */*\r\nConnection: close\r\n\r\n"
                s.sendall(payload.encode('utf-8'))
                
                while True:
                    response = s.recv(1024)
                    if not response:
                        break  
                s.close()
            except Exception:
                pass  
                
        threading.Thread(target=worker, daemon=True).start()

