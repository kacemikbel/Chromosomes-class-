from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt5.QtCore import Qt
import user_manager

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class ChangePasswordWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Change Password')
        self.setFixedSize(320, 220)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        self.user_label = QLabel('Username:')
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText('Enter your username')
        self.current_label = QLabel('Current Password:')
        self.current_input = QLineEdit()
        self.current_input.setEchoMode(QLineEdit.Password)
        self.current_input.setPlaceholderText('Current password')
        self.new_label = QLabel('New Password:')
        self.new_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.new_input.setPlaceholderText('New password')
        self.confirm_label = QLabel('Confirm New Password:')
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText('Confirm new password')
        self.submit_btn = QPushButton('Change Password')
        self.submit_btn.clicked.connect(self.handle_change)
        for w in [self.user_label, self.user_input, self.current_label, self.current_input, self.new_label, self.new_input, self.confirm_label, self.confirm_input, self.submit_btn]:
            layout.addWidget(w)

    def handle_change(self):
        username = self.user_input.text().strip()
        current = self.current_input.text()
        new = self.new_input.text()
        confirm = self.confirm_input.text()
        if not username or not current or not new or not confirm:
            QMessageBox.warning(self, 'Error', 'All fields are required!')
            return
        if new != confirm:
            QMessageBox.warning(self, 'Error', 'New passwords do not match!')
            return
        if not user_manager.change_password(username, current, new):
            QMessageBox.warning(self, 'Error', 'Current password is incorrect!')
            return
        QMessageBox.information(self, 'Success', 'Password changed successfully!')
        self.accept() 