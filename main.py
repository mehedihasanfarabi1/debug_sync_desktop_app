# main.py
import sys
import logging
import logging.config
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QCoreApplication
from PySide6.QtGui import QFont
from app.gui.login_window import LoginWindow
from app.config import LOGGING_CONFIG

def setup_logging():
    """Setup logging configuration"""
    logging.config.dictConfig(LOGGING_CONFIG)
    # Set PySide6 logging level
    logging.getLogger("PySide6").setLevel(logging.WARNING)

def main():
    # Setup logging
    setup_logging()
    
    # Create application
    app = QApplication(sys.argv)
    
    # Set application name
    app.setApplicationName("ColdStore Desktop")
    app.setOrganizationName("ColdStore")
    
    # Deprecated attributes, use application settings instead
    # QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)  # Deprecated
    
    # High DPI settings
    app.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # Set font
    font = QFont("Roboto", 10)
    app.setFont(font)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show login window
    window = LoginWindow()
    window.show()
    
    # Execute application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()