from PyQt5.QtWidgets import QDialog, QVBoxLayout, QPushButton
from PyQt5.QtCore import Qt

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class SettingsWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Settings')
        self.setFixedSize(300, 180)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        self.change_pass_btn = QPushButton('Change Password')
        self.create_user_btn = QPushButton('Create New User')
        self.change_pass_btn.setFixedHeight(40)
        self.create_user_btn.setFixedHeight(40)
        layout.addWidget(self.change_pass_btn)
        layout.addWidget(self.create_user_btn)
        self.change_pass_btn.clicked.connect(self.open_change_password)
        self.create_user_btn.clicked.connect(self.open_create_user)

    def open_change_password(self):
        from change_password_window import ChangePasswordWindow
        dlg = ChangePasswordWindow(self)
        dlg.exec_()

    def open_create_user(self):
        from create_user_window import CreateUserWindow
        dlg = CreateUserWindow(self)
        dlg.exec_() 