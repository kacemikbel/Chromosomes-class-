import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

                           QLabel, QLineEdit, QPushButton, QMessageBox, QSpacerItem, QSizePolicy)
from PyQt5.QtGui import QPixmap, QPalette, QBrush, QFont, QIcon
from PyQt5.QtCore import Qt, QSize
from main_window import MainWindow
import user_manager

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login")
        self.showFullScreen()

        # Set background image
        self.set_background_image("layout_creation_of_Karyogram/newback.png")

        # Main central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.setAlignment(Qt.AlignCenter)

        # Add settings button to the top left
        settings_button = QPushButton()
        settings_button.setIcon(QIcon('layout_creation_of_Karyogram/ss.png'))
        settings_button.setIconSize(QSize(32, 32))
        settings_button.setFixedSize(40, 40)
        settings_button.setStyleSheet('''
            QPushButton {
                background: transparent;
                border: none;
            }
            QPushButton:hover {
                background: rgba(52, 152, 219, 0.15);
                border-radius: 8px;
            }
        ''')
        settings_button.setCursor(Qt.PointingHandCursor)
        settings_button.clicked.connect(self.open_settings_window)

        # Add to the main layout (top left)
        top_left_layout = QHBoxLayout()
        top_left_layout.addWidget(settings_button, alignment=Qt.AlignLeft)
        top_left_layout.addStretch(1)
        main_layout.insertLayout(0, top_left_layout)

        # Rectangle widget (fully transparent)
        rect_widget = QWidget()
        rect_widget.setFixedSize(400, 220)
        rect_widget.setStyleSheet("background: transparent; border: none;")

        rect_layout = QVBoxLayout(rect_widget)
        rect_layout.setAlignment(Qt.AlignCenter)
        rect_layout.setContentsMargins(24, 18, 24, 18)  # Tighter margins
        rect_layout.setSpacing(12)

        # Title with no background, just white text
        title_widget = QWidget()
        title_layout = QHBoxLayout(title_widget)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_label = QLabel("Login to the CDP system")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        title_label.setStyleSheet("color: white; background: none; padding: 0;")
        title_label.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(title_label)
        title_widget.setStyleSheet("")
        rect_layout.addWidget(title_widget)
        rect_layout.addSpacing(18)

        # Username row with background, hover, and focus effect
        username_row_widget = QWidget()
        username_row_widget.setStyleSheet("""
            QWidget { background-color: rgba(255,255,255,0.18); border-radius: 6px; }
            QWidget:hover, QWidget:focus-within { background-color: rgba(255,255,255,0.85); }
        """)
        username_row = QHBoxLayout(username_row_widget)
        username_row.setContentsMargins(6, 2, 6, 2)
        username_row.setAlignment(Qt.AlignCenter)
        self.username_label = QLabel("Username:")
        self.username_label.setStyleSheet("color: #222; font-size: 14px; font-weight: bold; min-width: 80px; background: transparent;")
        self.username_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setFixedWidth(180)
        self.username_input.setFixedHeight(28)
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 4px 8px;
                border: 1px solid rgba(52, 152, 219, 0.7);
                border-radius: 6px;
                background: rgba(255,255,255,0.25);
                font-size: 13px;
                color: #333;
                transition: background 0.3s;
            }
            QLineEdit:hover, QLineEdit:focus {
                background: rgba(255,255,255,0.95);
            }
        """)
        self.username_input.returnPressed.connect(self.handle_login)
        username_row.addWidget(self.username_label)
        username_row.addSpacing(10)
        username_row.addWidget(self.username_input)
        rect_layout.addWidget(username_row_widget)
        rect_layout.addSpacing(10)

        # Password row with background, hover, and focus effect
        password_row_widget = QWidget()
        password_row_widget.setStyleSheet("""
            QWidget { background-color: rgba(255,255,255,0.18); border-radius: 6px; }
            QWidget:hover, QWidget:focus-within { background-color: rgba(255,255,255,0.85); }
        """)
        password_row = QHBoxLayout(password_row_widget)
        password_row.setContentsMargins(6, 2, 6, 2)
        password_row.setAlignment(Qt.AlignCenter)
        self.password_label = QLabel("Password:")
        self.password_label.setStyleSheet("color: #222; font-size: 14px; font-weight: bold; min-width: 80px; background: transparent;")
        self.password_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedWidth(180)
        self.password_input.setFixedHeight(28)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 4px 8px;
                border: 1px solid rgba(52, 152, 219, 0.7);
                border-radius: 6px;
                background: rgba(255,255,255,0.25);
                font-size: 13px;
                color: #333;
                transition: background 0.3s;
            }
            QLineEdit:hover, QLineEdit:focus {
                background: rgba(255,255,255,0.95);
            }
        """)
        self.password_input.returnPressed.connect(self.handle_login)
        password_row.addWidget(self.password_label)
        password_row.addSpacing(10)
        password_row.addWidget(self.password_input)
        rect_layout.addWidget(password_row_widget)
        rect_layout.addSpacing(14)

        # Login button with background and hover effect
        self.login_button = QPushButton("Login")
        self.login_button.setFixedWidth(180)
        self.login_button.setFixedHeight(28)
        self.login_button.setStyleSheet('''
            QPushButton {
                padding: 4px 8px;
                background-color: rgba(52, 152, 219, 0.25);
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                transition: background 0.3s, transform 0.2s;
            }
            QPushButton:hover {
                background-color: rgba(41, 128, 185, 0.95);
                transform: scale(1.02);
            }
        ''')
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.clicked.connect(self.handle_login)
        rect_layout.addWidget(self.login_button, alignment=Qt.AlignCenter)

        # Center the rectangle horizontally and move it a bit down
        hbox = QHBoxLayout()
        hbox.addStretch(1)
        hbox.addWidget(rect_widget)
        hbox.addStretch(1)
        main_layout.addStretch(2)  # More stretch before to move panel down
        main_layout.addLayout(hbox)
        main_layout.addStretch(1)  # Less stretch after

    def set_background_image(self, image_path):
        try:
            palette = QPalette()
            pixmap = QPixmap(image_path)
            scaled_pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            palette.setBrush(QPalette.Window, QBrush(scaled_pixmap))
            self.setPalette(palette)
        except Exception as e:
            print(f"Error loading background image: {e}")

    def handle_login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter both username and password!")
            return
        if user_manager.check_user(username, password):
            self.open_main_window()
        else:
            QMessageBox.warning(self, "Error", "Invalid username or password!")

    def open_main_window(self):
        self.main_window = MainWindow()
        self.main_window.show()
        self.close()

    def open_settings_window(self):
        from settings_window import SettingsWindow
        self.settings_window = SettingsWindow(self)
        self.settings_window.show()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            reply = QMessageBox.question(
                self,
                "Exit Confirmation",
                "Are you sure you want to leave?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.close()
            else:
                event.ignore()
        else:
            super().keyPressEvent(event)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec_()) 