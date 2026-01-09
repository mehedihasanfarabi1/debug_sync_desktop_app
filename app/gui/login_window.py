# app/gui/login_window.py
import sys
from datetime import datetime
from typing import Dict
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from app.auth.login_manager import login
from app.gui.dashboard_window import DashboardWindow
from app.gui.frameless_window import FramelessWindow
from app.sync.sync_manager import sync_manager
from app.db.postgrey_handler import db_handler
import logging

logger = logging.getLogger(__name__)

class LoginWindow(FramelessWindow):
    def __init__(self):
        super().__init__()
        
        # Initialize database
        try:
            db_handler.init_tables()
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
        
        # Window setup
        self.setWindowTitle("ColdStore Desktop - Login")
        self.resize(580, 650)
        self.center_on_screen()
        
        # Setup login UI
        self.setup_login_ui()
        
        # Focus on email field
        self.email_input.setFocus()
        
        # Check for saved credentials
        self.check_saved_credentials()
        
        # Setup network status
        self.setup_status_indicator()
        
        # Start network check timer
        self.network_timer = QTimer()
        self.network_timer.timeout.connect(self.check_network_status)
        self.network_timer.start(5000)  # Check every 5 seconds
        
        # Initial network check
        QTimer.singleShot(1000, self.check_network_status)
        
        # Fade in animation
        self.setWindowOpacity(0)
        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(250)
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
        self.fade_animation.start()
        
    def setup_status_indicator(self):
        """Setup online/offline status indicator"""
        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignRight)
        
        # Add to title bar if exists
        if hasattr(self, 'title_layout'):
            self.title_layout.insertWidget(1, self.status_label)
    
    def check_saved_credentials(self):
        """Check if there are saved credentials"""
        try:
            email = db_handler.get_app_config('last_login_email')
            remember_me = db_handler.get_app_config('remember_me')
            
            if email and remember_me == 'true':
                self.email_input.setText(email)
                self.remember_check.setChecked(True)
                self.password_input.setFocus()
        except:
            pass
    
    def setup_login_ui(self):
        # Clear any existing widgets
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Main container for login
        login_container = QWidget()
        login_container.setObjectName("loginContainer")
        
        # Main layout
        main_layout = QVBoxLayout(login_container)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header section
        header_widget = QWidget()
        header_widget.setObjectName("headerWidget")
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(30, 30, 30, 15)
        header_layout.setSpacing(10)
        
        # App icon and title
        icon_label = QLabel("🏬")
        icon_label.setObjectName("appIcon")
        icon_label.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel("ColdStore Desktop")
        title_label.setObjectName("appTitle")
        title_label.setAlignment(Qt.AlignCenter)
        
        subtitle_label = QLabel("Inventory Management System")
        subtitle_label.setObjectName("appSubtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        
        # Network status
        self.network_status = QLabel("Checking network...")
        self.network_status.setObjectName("networkStatus")
        self.network_status.setAlignment(Qt.AlignCenter)
        
        header_layout.addWidget(icon_label)
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        header_layout.addWidget(self.network_status)
        
        # Form section
        form_widget = QWidget()
        form_widget.setObjectName("formWidget")
        form_layout = QVBoxLayout(form_widget)
        form_layout.setContentsMargins(30, 0, 30, 20)
        form_layout.setSpacing(10)
        
        # Email input
        email_widget = QWidget()
        email_layout = QVBoxLayout(email_widget)
        email_layout.setContentsMargins(0, 0, 0, 0)
        email_layout.setSpacing(8)
        
        email_label = QLabel("Email Address")
        email_label.setObjectName("inputLabel")
        
        email_input_widget = QWidget()
        email_input_layout = QHBoxLayout(email_input_widget)
        email_input_layout.setContentsMargins(0, 0, 0, 0)
        email_input_layout.setSpacing(12)
        
        email_icon = QLabel("✉️")
        email_icon.setObjectName("inputIcon")
        email_icon.setFixedSize(20, 36)
        
        self.email_input = QLineEdit()
        self.email_input.setObjectName("emailInput")
        self.email_input.setPlaceholderText("Enter your email address")
        self.email_input.setMinimumHeight(36)
        
        email_input_layout.addWidget(email_icon)
        email_input_layout.addWidget(self.email_input, 1)
        email_layout.addWidget(email_label)
        email_layout.addWidget(email_input_widget)
        
        # Password input
        password_widget = QWidget()
        password_layout = QVBoxLayout(password_widget)
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(8)
        
        password_label = QLabel("Password")
        password_label.setObjectName("inputLabel")
        
        password_input_widget = QWidget()
        password_input_layout = QHBoxLayout(password_input_widget)
        password_input_layout.setContentsMargins(0, 0, 0, 0)
        password_input_layout.setSpacing(12)
        
        password_icon = QLabel("🔒")
        password_icon.setObjectName("inputIcon")
        password_icon.setFixedSize(20, 36)
        
        self.password_input = QLineEdit()
        self.password_input.setObjectName("passwordInput")
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(36)
        
        self.show_password_btn = QPushButton("👁")
        self.show_password_btn.setObjectName("showPasswordBtn")
        self.show_password_btn.setFixedSize(36, 36)
        self.show_password_btn.setCursor(Qt.PointingHandCursor)
        self.show_password_btn.clicked.connect(self.toggle_password_visibility)
        
        password_input_layout.addWidget(password_icon)
        password_input_layout.addWidget(self.password_input, 1)
        password_input_layout.addWidget(self.show_password_btn)
        password_layout.addWidget(password_label)
        password_layout.addWidget(password_input_widget)
        
        # Options
        options_widget = QWidget()
        options_widget.setObjectName("optionsWidget")
        options_layout = QHBoxLayout(options_widget)
        options_layout.setContentsMargins(0, 4, 0, 0)
        
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setObjectName("rememberCheck")
        
        self.auto_sync_check = QCheckBox("Enable auto-sync")
        self.auto_sync_check.setObjectName("autoSyncCheck")
        self.auto_sync_check.setChecked(True)
        self.auto_sync_check.setToolTip("Automatically sync data with server")
        
        forgot_password_btn = QPushButton("Forgot Password?")
        forgot_password_btn.setObjectName("forgotPasswordBtn")
        forgot_password_btn.setFlat(True)
        forgot_password_btn.setCursor(Qt.PointingHandCursor)
        
        options_layout.addWidget(self.remember_check)
        options_layout.addWidget(self.auto_sync_check)
        options_layout.addStretch()
        options_layout.addWidget(forgot_password_btn)
        
        # Error label
        self.error_label = QLabel()
        self.error_label.setObjectName("errorLabel")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        
        # Login button
        self.login_button = QPushButton("Login")
        self.login_button.setObjectName("loginButton")
        self.login_button.setMinimumHeight(48)
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.clicked.connect(self.handle_login)
        
        # Loading container
        self.loading_container = QWidget()
        self.loading_container.setObjectName("loadingContainer")
        self.loading_container.hide()
        loading_layout = QVBoxLayout(self.loading_container)
        loading_layout.setAlignment(Qt.AlignCenter)
        loading_layout.setSpacing(10)
        
        self.loading_indicator = QLabel()
        self.loading_indicator.setFixedSize(40, 40)
        self.loading_indicator.setObjectName("loadingIndicator")
        
        self.loading_text = QLabel("Authenticating...")
        self.loading_text.setObjectName("loadingText")
        
        loading_layout.addWidget(self.loading_indicator)
        loading_layout.addWidget(self.loading_text)
        
        # Add all widgets to form
        form_layout.addWidget(email_widget)
        form_layout.addWidget(password_widget)
        form_layout.addWidget(options_widget)
        form_layout.addWidget(self.error_label)
        form_layout.addWidget(self.login_button)
        form_layout.addWidget(self.loading_container)
        
        # Footer
        footer_widget = QWidget()
        footer_widget.setObjectName("footerWidget")
        footer_layout = QVBoxLayout(footer_widget)
        footer_layout.setContentsMargins(40, 20, 40, 30)
        
        version_label = QLabel("Version 1.0.0 | Local PostgreSQL Mode")
        version_label.setObjectName("versionLabel")
        version_label.setAlignment(Qt.AlignCenter)
        
        footer_label = QLabel("© 2024 ColdStore Desktop. All rights reserved.")
        footer_label.setObjectName("footerLabel")
        footer_label.setAlignment(Qt.AlignCenter)
        
        footer_layout.addWidget(version_label)
        footer_layout.addWidget(footer_label)
        
        # Add all sections
        main_layout.addWidget(header_widget)
        main_layout.addWidget(form_widget, 1)
        main_layout.addWidget(footer_widget)
        
        self.content_layout.addWidget(login_container)
        self.set_login_styles()
        
        # Connect Enter key
        self.email_input.returnPressed.connect(self.handle_login)
        self.password_input.returnPressed.connect(self.handle_login)
    
    def set_login_styles(self):
        # ... (keep your existing styles, just add new ones if needed)
        style = """
            /* Keep all your existing styles */
            #autoSyncCheck {
                color: #34495e;
                font-size: 14px;
                font-weight: 500;
            }
        """
        self.setStyleSheet(self.styleSheet() + style)
    
    def toggle_password_visibility(self):
        if self.password_input.echoMode() == QLineEdit.Password:
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.show_password_btn.setText("👁️")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.show_password_btn.setText("👁")
    
    def show_error(self, message):
        self.error_label.setText(message)
        self.error_label.show()
        QTimer.singleShot(5000, self.error_label.hide)
    
    def show_loading(self, show=True, message="Authenticating..."):
        if show:
            self.loading_text.setText(message)
            self.login_button.setEnabled(False)
            self.loading_container.show()
        else:
            self.login_button.setEnabled(True)
            self.loading_container.hide()
    
    def check_network_status(self):
        """Check network status and update UI"""
        try:
            import requests
            from app.config import API_URL
            
            response = requests.get(API_URL, timeout=2)
            if response.status_code in [200, 401, 403]:
                self.network_status.setText("🟢 Server Online - Sync Available")
                self.network_status.setStyleSheet("""
                    #networkStatus {
                        color: #27ae60;
                        background-color: #e8f8f0;
                    }
                """)
                return True
        except:
            self.network_status.setText("🔴 Server Offline - Local Mode Only")
            self.network_status.setStyleSheet("""
                #networkStatus {
                    color: #e74c3c;
                    background-color: #fdedec;
                }
            """)
            return False
    
    def handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        
        # Validation
        if not email or not password:
            self.show_error("Please enter email and password")
            return
        
        self.show_loading(True, "Logging in...")
        self.error_label.hide()
        
        # Perform login in background
        QTimer.singleShot(100, lambda: self.perform_login(email, password))
    
    def perform_login(self, email: str, password: str):
        try:
            # Always login locally
            result = login(email, password)
            
            if result['success']:
                self.handle_successful_login(result, email, password)
            else:
                self.show_loading(False)
                self.show_error(result.get('error', 'Invalid credentials'))
                self.password_input.clear()
                self.password_input.setFocus()
                
        except Exception as e:
            self.show_loading(False)
            self.show_error(f"Login error: {str(e)}")
    
    def handle_successful_login(self, result: Dict, email: str, password: str):
        user = result['user']
        
        # Store remember me preference
        remember_me = 'true' if self.remember_check.isChecked() else 'false'
        db_handler.set_app_config('remember_me', remember_me)
        
        # Try to get API token and sync if network is available
        self.show_loading(True, "Checking for updates...")
        
        QTimer.singleShot(100, lambda: self.try_sync_and_open_dashboard(user, email, password))

    def try_sync_and_open_dashboard(self, user: Dict, email: str, password: str):
        try:
            logger.info("Attempting to sync with server...")
            
            # Check if server is reachable
            if sync_manager.check_server_status():
                logger.info("Server is reachable, attempting API login...")
                
                # Try to get API token for sync
                if sync_manager.login_to_api(email, password):
                    logger.info("API login successful, starting sync...")
                    
                    # Perform initial sync
                    self.show_loading(True, "Syncing data from server...")
                    
                    if sync_manager.full_sync():
                        # Start auto-sync if enabled
                        if self.auto_sync_check.isChecked():
                            sync_manager.start_auto_sync()
                        
                        logger.info("Sync completed successfully")
                        self.show_loading(True, "Sync completed! Loading dashboard...")
                    else:
                        logger.warning("Sync failed or partial")
                        self.show_loading(True, "Sync incomplete, loading dashboard...")
                else:
                    logger.warning("API login failed")
                    self.show_loading(True, "Cannot sync with server, loading local data...")
            else:
                logger.warning("Server not reachable")
                self.show_loading(True, "Server offline, loading local data...")
            
            # Open dashboard after short delay
            QTimer.singleShot(1000, lambda: self.open_dashboard(user))
            
        except Exception as e:
            logger.error(f"Sync error: {e}")
            self.show_loading(True, "Sync error, loading local data...")
            QTimer.singleShot(1000, lambda: self.open_dashboard(user))
    
    def open_dashboard(self, user_data: Dict):
        """Open dashboard window"""
        self.dashboard = DashboardWindow(user_data)
        self.dashboard.show()
        
        # Fade out animation
        self.fade_out = QPropertyAnimation(self, b"windowOpacity")
        self.fade_out.setDuration(300)
        self.fade_out.setStartValue(1)
        self.fade_out.setEndValue(0)
        self.fade_out.finished.connect(self.close)
        self.fade_out.start()
    
    def center_on_screen(self):
        screen = QApplication.primaryScreen().geometry()
        window_geometry = self.geometry()
        x = (screen.width() - window_geometry.width()) // 2
        y = (screen.height() - window_geometry.height()) // 2
        self.move(x, y)
    
    def closeEvent(self, event):
        """Handle window close"""
        if hasattr(self, 'network_timer'):
            self.network_timer.stop()
        
        sync_manager.stop_auto_sync()
        db_handler.close_connection()
        
        event.accept()