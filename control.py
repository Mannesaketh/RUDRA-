from PyQt6.QtWidgets import (QWidget, QLabel, QLineEdit, QPushButton,

                             QVBoxLayout, QMessageBox, QFrame)

from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve

from PyQt6.QtGui import QFont, QPixmap

from dashboard1 import DashboardWindow

import os



class LoginWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("RUDRA Login")

        self.setGeometry(400, 300, 400, 550)  # Increased height for logo and spacing

        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)

        self.setStyleSheet("""

            LoginWindow {

                background-color: #222b33;

            }

            QLabel {

                color: #ecf0f1;

                font-size: 14px;

            }

            QLineEdit {

                padding: 12px;

                border: 1px solid #34495e;

                border-radius: 8px;

                background-color: #2c3e50;

                color: #ecf0f1;

                font-size: 14px;

            }

            QLineEdit:focus {

                border: 1px solid #5dade2;

            }

            QPushButton {

                background-color: #5dade2;

                color: white;

                padding: 12px;

                border: none;

                border-radius: 8px;

                font-size: 14px;

                font-weight: bold;

            }

            QPushButton:hover {

                background-color: #4b9cd3;

            }

            QPushButton:pressed {

                background-color: #3a8ac8;

            }

            #TitleLabel {

                font-size: 20px;

                font-weight: bold;

                margin-bottom: 10px;

            }

            #FormFrame {

                background-color: #2c3e50;

                border-radius: 15px;

                padding: 25px;

                border: 1px solid #34495e;

            }

        """)

        self.init_ui()

        self.animation = QPropertyAnimation(self, b"windowOpacity")

        self.animation.setDuration(500)

        self.animation.setStartValue(0.0)

        self.animation.setEndValue(1.0)

        self.animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

        self.animation.start()



    def init_ui(self):

        # Main layout

        layout = QVBoxLayout()

        layout.setSpacing(15)

       

        # Logo Label

        logo_label = QLabel()

        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_path = os.path.join(os.path.dirname(__file__), "assets", "astra_logo.png")

        if os.path.exists(logo_path):

            pixmap = QPixmap(logo_path)

            if not pixmap.isNull():

                # Scale the logo to 200x200 pixels while maintaining aspect ratio

                scaled = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio,

                                      Qt.TransformationMode.SmoothTransformation)

                logo_label.setPixmap(scaled)

            else:

                # Image file exists but failed to load — show fallback text

                logo_label.setText("RUDRA")

        else:

            # Image file not found — show fallback text

            logo_label.setText("RUDRA")



        layout.addWidget(logo_label)

       

        # Title label

        title_label = QLabel("🔑 RUDRA Security Access")

        title_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))

        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label.setObjectName("TitleLabel")

        layout.addWidget(title_label)

       

        # Create a frame for the login form

        form_frame = QFrame()

        form_frame.setObjectName("FormFrame")

        form_layout = QVBoxLayout()

        form_layout.setSpacing(15)

       

        # Input field

        input_label = QLabel("Enter Security Code:")

        self.input = QLineEdit()

        self.input.setPlaceholderText("Enter Security Code")

        self.input.setEchoMode(QLineEdit.EchoMode.Password)  # Show dots instead of text

        self.input.returnPressed.connect(self.check_login)  # Add Enter key functionality

       

        # Login button

        self.login_btn = QPushButton("Login")

        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.login_btn.clicked.connect(self.check_login)

       

        # Add widgets to form layout

        form_layout.addWidget(input_label)

        form_layout.addWidget(self.input)

        form_layout.addWidget(self.login_btn)

        form_frame.setLayout(form_layout)

       

        # Add form frame to main layout

        layout.addWidget(form_frame)

       

        # Add some spacing at the bottom

        layout.addStretch()

       

        self.setLayout(layout)



    def check_login(self):

        # Disable the button and input while checking

        self.login_btn.setEnabled(False)

        self.input.setEnabled(False)

       

        allowed_passwords = ["rudra", "RUDRA", "Rudra"]

        if self.input.text().lower() in [p.lower() for p in allowed_passwords]:

            self.dashboard = DashboardWindow()

            self.dashboard.show()

            self.close()

        else:

            QMessageBox.warning(self, "Login Failed", "Incorrect Security Code")

            # Re-enable the button and input

            self.login_btn.setEnabled(True)

            self.input.setEnabled(True)

            # Clear the input and set focus

            self.input.clear()

            self.input.setFocus()

