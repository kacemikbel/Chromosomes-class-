import re
import random
import string
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox, QHBoxLayout, QSpacerItem, QSizePolicy, QWidget
from PyQt5.QtCore import Qt
import user_manager

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

def check_password_strength(password):
    length = len(password) >= 12
    upper = re.search(r'[A-Z]', password) is not None
    symbol = re.search(r'[@#$%^&+=!]', password) is not None
    if length and upper and symbol:
        return 'Strong', 'green'
    elif len(password) >= 8 and (upper or symbol):
        return 'Medium', 'orange'
    elif len(password) > 0:
        return 'Weak', 'red'
    else:
        return '', 'black'

def generate_strong_password():
    chars = string.ascii_letters + string.digits + '@#$%^&+=!'
    while True:
        pwd = ''.join(random.choice(chars) for _ in range(14))
        if (re.search(r'[A-Z]', pwd) and re.search(r'[@#$%^&+=!]', pwd)):
            return pwd

class SuggestPasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Suggested Password')
        self.setModal(True)
        self.setMinimumSize(350, 180)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        self.pwd_label = QLabel()
        self.pwd_label.setStyleSheet('font-size: 22px; color: #2980b9; padding: 12px; background: #f0f6ff; border-radius: 8px;')
        self.pwd_label.setAlignment(Qt.AlignCenter)
        self.pwd_label.setWordWrap(True)
        layout.addWidget(self.pwd_label)
        btn_row = QHBoxLayout()
        self.continue_btn = QPushButton('Continue with this password')
        self.regen_btn = QPushButton('Regenerate')
        self.continue_btn.setFixedHeight(36)
        self.regen_btn.setFixedHeight(36)
        btn_row.addWidget(self.continue_btn)
        btn_row.addWidget(self.regen_btn)
        layout.addLayout(btn_row)
        self.continue_btn.clicked.connect(self.accept)
        self.regen_btn.clicked.connect(self.regenerate)
        self.password = ''
        self.regenerate()

    def regenerate(self):
        self.password = generate_strong_password()
        self.pwd_label.setText(self.password)

    def get_password(self):
        return self.password

class CreateUserWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Create New User')
        self.setMinimumSize(420, 420)
        self.resize(480, 480)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignTop)
        layout.setSpacing(18)

        label_style = 'font-size: 16px; font-weight: bold;'
        input_style = 'font-size: 16px; padding: 8px;'
        button_style = 'font-size: 16px; padding: 10px;'

        self.user_label = QLabel('Username:')
        self.user_label.setStyleSheet(label_style)
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText('Enter username')
        self.user_input.setStyleSheet(input_style)
        self.user_input.setFixedHeight(38)
        layout.addWidget(self.user_label)
        layout.addWidget(self.user_input)

        self.suggest_btn = QPushButton('Suggest Password')
        self.suggest_btn.setStyleSheet(button_style)
        self.suggest_btn.setFixedHeight(38)
        self.suggest_btn.clicked.connect(self.open_suggest_dialog)
        layout.addWidget(self.suggest_btn)

        self.pass_label = QLabel('Password:')
        self.pass_label.setStyleSheet(label_style)
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setPlaceholderText('Enter password')
        self.pass_input.setStyleSheet(input_style)
        self.pass_input.setFixedHeight(38)
        self.pass_input.textChanged.connect(self.update_strength)
        layout.addWidget(self.pass_label)
        layout.addWidget(self.pass_input)

        self.strength_label = QLabel('Password strength:')
        self.strength_label.setStyleSheet('font-size: 15px; font-weight: bold; margin-bottom: 6px;')
        self.strength_label.setAlignment(Qt.AlignLeft)
        layout.addWidget(self.strength_label)

        self.confirm_label = QLabel('Confirm Password:')
        self.confirm_label.setStyleSheet(label_style)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText('Confirm password')
        self.confirm_input.setStyleSheet(input_style)
        self.confirm_input.setFixedHeight(38)
        layout.addWidget(self.confirm_label)
        layout.addWidget(self.confirm_input)

        layout.addSpacerItem(QSpacerItem(0, 10, QSizePolicy.Minimum, QSizePolicy.Expanding))
        self.submit_btn = QPushButton('Create User')
        self.submit_btn.setStyleSheet('font-size: 18px; padding: 12px; font-weight: bold; background: #3498db; color: white; border-radius: 8px;')
        self.submit_btn.setFixedHeight(44)
        layout.addWidget(self.submit_btn)
        self.submit_btn.clicked.connect(self.handle_create)

    def update_strength(self):
        pwd = self.pass_input.text()
        strength, color = check_password_strength(pwd)
        self.strength_label.setText(f'Password strength: {strength}')
        self.strength_label.setStyleSheet(f'font-size: 15px; font-weight: bold; color: {color}; margin-bottom: 6px;')

    def open_suggest_dialog(self):
        dlg = SuggestPasswordDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            pwd = dlg.get_password()
            self.pass_input.setText(pwd)
            self.confirm_input.setText(pwd)

    def handle_create(self):
        username = self.user_input.text().strip()
        password = self.pass_input.text()
        confirm = self.confirm_input.text()
        strength, _ = check_password_strength(password)
        if not username or not password or not confirm:
            QMessageBox.warning(self, 'Error', 'All fields are required!')
            return
        if password != confirm:
            QMessageBox.warning(self, 'Error', 'Passwords do not match!')
            return
        if strength != 'Strong':
            QMessageBox.warning(self, 'Error', 'Password must be at least 12 characters, include an uppercase letter, and a symbol!')
            return
        if not user_manager.add_user(username, password):
            QMessageBox.warning(self, 'Error', 'Username already exists!')
            return
        QMessageBox.information(self, 'Success', 'User created successfully!')
        self.accept() 