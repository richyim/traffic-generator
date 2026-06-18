from PySide6.QtWidgets import QWidget, QFrame

class ConveyorTrack(QWidget):
    def __init__(self, parent, config, qss_content):
        super().__init__(parent)
        self.cfg = config
        self.bricks = []
        
        self.setFixedHeight(80)
        self.setStyleSheet(f"background-color: {self.cfg.belt_color}; border-radius: 4px;")
        self.build_bricks(qss_content)
        
    def build_bricks(self, qss_content):
        for i in range(self.cfg.num_bricks):
            brick = QFrame(self)
            brick.resize(self.cfg.brick_width, self.cfg.brick_height)
            
            if qss_content:
                brick.setStyleSheet(qss_content)
            else:
                brick.setStyleSheet("background-color: #5C2E16; border: 2px solid #3E1F0F; border-radius: 3px;")
            
            x_pos = i * (self.cfg.brick_width + self.cfg.spacing)
            y_pos = (self.height() - self.cfg.brick_height) // 2
            
            brick.move(x_pos, y_pos)
            self.bricks.append(brick)

    def step_animation(self):
        track_width = self.width()
        for brick in self.bricks:
            current_x = brick.x()
            new_x = current_x + self.cfg.speed
            
            if new_x > track_width:
                total_loop_width = self.cfg.num_bricks * (self.cfg.brick_width + self.cfg.spacing)
                new_x = current_x - total_loop_width + self.cfg.speed
                
            brick.move(new_x, brick.y())

