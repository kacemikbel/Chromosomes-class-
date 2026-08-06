import os
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar
from PyQt5.QtCore import Qt, QTimer, QElapsedTimer

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class FancyWaitDialog(QDialog):
    def __init__(self, parent=None, max_time_ms=15000):  # max_time_ms: max expected detection time
        super().__init__(parent)
        self.setWindowTitle("Please Wait")
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setMinimum(0)
        self.progress.setMaximum(100)
        self.progress.setValue(0)
        self.progress.setFixedHeight(40)
        self.progress.setStyleSheet('''
            QProgressBar {
                border: 2px solid #3498db;
                border-radius: 10px;
                text-align: center;
                font-size: 18px;
                background: #f0f0f0;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 10px;
            }
        ''')
        layout.addWidget(self.progress)
        # Countdown label (hidden by default)
        self.countdown_label = QLabel()
        self.countdown_label.setAlignment(Qt.AlignCenter)
        self.countdown_label.setStyleSheet("font-size: 16px; color: #e67e22; margin-top: 10px;")
        self.countdown_label.hide()
        layout.addWidget(self.countdown_label)
        # Message for classification phase
        self.message_label = QLabel("Please wait…")
        self.message_label.setAlignment(Qt.AlignCenter)
        self.message_label.setStyleSheet("font-size: 18px; color: #000; margin-top: 18px;")
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        self.setFixedSize(600, 240)
        # Timer for progress animation
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)
        self.elapsed = QElapsedTimer()
        self.max_time_ms = max_time_ms
        self.running = False
        # Timer for countdown
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self.update_countdown)
        self.countdown_seconds = 0
        self.countdown_active = False
    def set_running(self, running=True):
        self.running = running
        if running:
            self.progress.setValue(0)
            self.elapsed.start()
            self.timer.start(60)
        else:
            self.timer.stop()
    def update_progress(self):
        if not self.running:
            return
        elapsed_ms = self.elapsed.elapsed()
        percent = min(99, int((elapsed_ms / self.max_time_ms) * 100))
        self.progress.setValue(percent)
    def start_countdown(self, seconds):
        self.countdown_seconds = seconds
        self.countdown_label.setText(f"Estimated time: {self.format_time(self.countdown_seconds)}")
        self.countdown_label.show()
        self.countdown_active = True
        self.countdown_timer.start(1000)
    def update_countdown(self):
        if not self.countdown_active:
            return
        if self.countdown_seconds > 0:
            self.countdown_seconds -= 1
            self.countdown_label.setText(f"Time left: {self.format_time(self.countdown_seconds)}")
        else:
            self.countdown_label.setText("Done!")
            self.countdown_timer.stop()
            self.countdown_active = False
    def format_time(self, seconds):
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"
    def finish(self):
        self.set_running(False)
        self.progress.setValue(100)
        # Stop countdown if running
        self.countdown_timer.stop()
        self.countdown_active = False
        self.countdown_label.setText("Done!")
        QTimer.singleShot(300, self.accept)  # Small delay for smoothness
    def showEvent(self, event):
        self.set_running(True)
        self.move(self.parent().geometry().center() - self.rect().center())
        super().showEvent(event)
    def closeEvent(self, event):
        self.set_running(False)
        super().closeEvent(event)
    def set_message(self, text):
        self.message_label.setText(text) 