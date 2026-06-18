import os
import configparser

class AppConfig:
    def __init__(self, config_file="config.ini"):
        self.config_file = config_file
        self.load_defaults_and_read()

    def load_defaults_and_read(self):
        config = configparser.ConfigParser()
        
        if not os.path.exists(self.config_file):
            config['GUI'] = {
                'title': 'Traffic Generator',
                'photo_path': 'example.png',
                'window_bg_color': '#FFFFFF',
                'style_path': 'lib/styles.qss',
                'window_width': '600',
                'window_height': '320'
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
            config['DEBUG_SERVER'] = {
                'debug': 'false',
                'listen_port': '5001'
            }
            with open(self.config_file, 'w') as f:
                config.write(f)
                
        config.read(self.config_file)
        
        # GUI
        self.window_title = config.get('GUI', 'title', fallback='Traffic Generator')
        self.photo_path = config.get('GUI', 'photo_path', fallback='')
        self.window_bg_color = config.get('GUI', 'window_bg_color', fallback='#FFFFFF')
        self.style_path = config.get('GUI', 'style_path', fallback='lib/styles.qss')
        self.window_width = config.getint('GUI', 'window_width', fallback=600)
        self.window_height = config.getint('GUI', 'window_height', fallback=320)
        
        # Conveyor
        self.brick_width = config.getint('CONVEYOR', 'brick_width')
        self.brick_height = config.getint('CONVEYOR', 'brick_height')
        self.spacing = config.getint('CONVEYOR', 'spacing')
        self.speed = config.getint('CONVEYOR', 'speed')
        self.num_bricks = config.getint('CONVEYOR', 'num_bricks')
        self.belt_color = config.get('CONVEYOR', 'belt_color', fallback='#CFD8DC')
        
        # Network
        self.host = config.get('NETWORK', 'host')
        self.port = config.getint('NETWORK', 'port')
        self.interval_ms = config.getint('NETWORK', 'interval_ms')

        # Debug Server Additions
        self.debug = config.getboolean('DEBUG_SERVER', 'debug', fallback=False)
        self.listen_port = config.getint('DEBUG_SERVER', 'listen_port', fallback=5001)

