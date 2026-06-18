import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

class DebugServer:
    def __init__(self, config_obj):
        self.cfg = config_obj
        self.server = None
        self.thread = None

    def start(self):
        """Spins up the HTTP listener on a non-blocking background daemon thread."""
        # Create a closure handler to pass our config reference into the HTTP request processor
        config_ref = self.cfg
        
        class DebugHTTPHandler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                pass # Suppress terminal log floods to keep python stdout clean

            def do_GET(self):
                parsed_url = urlparse(self.path)
                query_params = parse_qs(parsed_url.query)
                
                # Extract the '?value=' query argument mapping array safely
                value_list = query_params.get('value', [])
                
                is_positive = False
                if value_list:
                    try:
                        # Convert the parameter into an integer step value
                        val = int(value_list[0])
                        if val > 0:
                            is_positive = True
                    except ValueError:
                        pass # Ignore malformed strings or non-numeric arguments safely

                # Flip runtime object variables based on extraction criteria
                if is_positive:
                    config_ref.debug = True
                    response_text = 'DEBUG ON (True)'
                else:
                    config_ref.debug = False
                    response_text = 'DEBUG OFF (False)'

                # Dispatch a clean standard HTTP 200 text/plain wrapper response back to curl
                self.send_response(200)
                self.send_header('Content-Type', 'text/plain')
                self.end_headers()
                self.wfile.write(response_text.encode('utf-8'))

        def run_server():
            try:
                # Force binding onto localhost interface with port parsed from config.ini
                self.server = HTTPServer(('127.0.0.1', self.cfg.listen_port), DebugHTTPHandler)
                self.server.serve_forever()
            except Exception:
                pass

        self.thread = threading.Thread(target=run_server, daemon=True)
        self.thread.start()

    def stop(self):
        """Cleans up sockets smoothly upon application termination."""
        if self.server:
            self.server.shutdown()
            self.server.server_close()

