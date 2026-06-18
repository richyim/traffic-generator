import sys
import os

# Initialize environment isolation first before importing PySide graphics bindings
from lib.environment import daemonize
daemonize()

from PySide6.QtWidgets import QApplication
from lib.conveyor_gui import MergedConveyorApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MergedConveyorApp()
    window.show()
    sys.exit(app.exec())

