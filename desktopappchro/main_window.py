import sys
import os
import subprocess
from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QFileDialog, QApplication, QDialog, QSizePolicy, QTextEdit, QScrollArea, QSlider, QMessageBox)
from PyQt5.QtGui import QPixmap, QPalette, QBrush, QMovie, QFont, QIcon, QPainter, QPen
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QByteArray, QThread, pyqtSignal, QUrl, QRect
from fancy_wait_dialog import FancyWaitDialog
from run_detection import run_detection_command
import threading
from bbox_drawer import BoundingBoxDialog
import json
from validator_dialog import ValidatorDialog
import shutil

# Delayed import to avoid circular import
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

LoginWindow = None

class PleaseWaitDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Please Wait")
        self.setModal(True)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        overlay = QWidget(self)
        overlay.setStyleSheet("background: rgba(0,0,0,0.35); border-radius: 20px;")
        overlay.setGeometry(0, 0, 400, 340)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(40, 40, 40, 40)
        # Advanced SVG spinner placeholder (replace with your own SVG/QML for more effect)
        spinner_label = QLabel()
        spinner_label.setAlignment(Qt.AlignCenter)
        clock_gif_path = os.path.join(os.path.dirname(__file__), "clock_spinner.gif")
        if os.path.exists(clock_gif_path):
            movie = QMovie(clock_gif_path)
            spinner_label.setMovie(movie)
            movie.start()
        else:
            spinner_label.setText("🕒")
            spinner_label.setStyleSheet("font-size: 64px;")
        layout.addWidget(spinner_label)
        # Message
        label = QLabel("<b>Please wait, the process will take a few seconds.</b>")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 18px; color: #3498db; margin-top: 20px;")
        layout.addWidget(label)
        self.setFixedSize(400, 340)
    def showEvent(self, event):
        self.move(self.parent().geometry().center() - self.rect().center())
        super().showEvent(event)

class DetectionThread(QThread):
    finished = pyqtSignal(str)
    def __init__(self, command_args, output_image_path):
        super().__init__()
        self.command_args = command_args
        self.output_image_path = output_image_path
    def run(self):
        from run_detection import run_detection_command
        output = run_detection_command(self.command_args)
        self.finished.emit(output)

class ClassificationThread(QThread):
    finished = pyqtSignal(str)
    def __init__(self, script_path):
        super().__init__()
        self.script_path = script_path
    def run(self):
        import subprocess
        process = subprocess.Popen([sys.executable, self.script_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()
        output = stdout.decode() + '\n' + stderr.decode()
        self.finished.emit(output)

class ClickableLabel(QLabel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setCursor(Qt.ArrowCursor)
        self.setStyleSheet("background: #fff; border-radius: 12px; transition: box-shadow 0.2s, border 0.2s;")
        self.drawing_enabled = False
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.bbox_rect = None
    def enable_drawing(self, enabled=True):
        self.drawing_enabled = enabled
        self.bbox_rect = None
        self.update()
    def mousePressEvent(self, event):
        if self.drawing_enabled and event.button() == Qt.LeftButton:
            self.drawing = True
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.bbox_rect = None
            self.update()
        elif event.button() == Qt.LeftButton:
            self.clicked()
        super().mousePressEvent(event)
    def mouseMoveEvent(self, event):
        if self.drawing_enabled and self.drawing:
            self.end_point = event.pos()
            self.update()
        super().mouseMoveEvent(event)
    def mouseReleaseEvent(self, event):
        if self.drawing_enabled and self.drawing:
            self.drawing = False
            self.end_point = event.pos()
            self.bbox_rect = (self.start_point, self.end_point)
            self.update()
        super().mouseReleaseEvent(event)
    def paintEvent(self, event):
        super().paintEvent(event)
        if self.drawing_enabled and (self.drawing or self.bbox_rect):
            painter = QPainter(self)
            pen = QPen(Qt.red, 2, Qt.DashLine)
            painter.setPen(pen)
            if self.drawing and self.start_point and self.end_point:
                rect = QRect(self.start_point, self.end_point)
                painter.drawRect(rect)
            elif self.bbox_rect:
                rect = QRect(self.bbox_rect[0], self.bbox_rect[1])
                painter.drawRect(rect)
    def clicked(self):
        pass

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        global LoginWindow
        if LoginWindow is None:
            from login import LoginWindow
        self.setWindowTitle("Main Application")
        self.showFullScreen()
        self.set_background_image("layout_creation_of_Karyogram/background1.png")
        self.uploaded_image_path = None
        self.result_image_path = None

        # Main layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left control panel
        left_panel = QWidget()
        left_panel.setFixedWidth(400)
        left_panel.setStyleSheet("background: rgba(255,255,255,0.95); border-top-right-radius: 30px; border-bottom-right-radius: 30px;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setAlignment(Qt.AlignTop)
        left_layout.setContentsMargins(30, 30, 30, 30)
        left_layout.setSpacing(20)

        upload_label = QLabel("Upload Image")
        upload_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #222;")
        left_layout.addWidget(upload_label)

        self.upload_button = QPushButton("Choose Image")
        self.upload_button.setStyleSheet("padding: 12px; font-size: 18px; background: #3498db; color: white; border-radius: 8px; transition: background 0.3s, transform 0.2s;")
        self.upload_button.setObjectName("uploadButton")
        self.upload_button.setCursor(Qt.PointingHandCursor)
        left_layout.addWidget(self.upload_button)
        self.upload_button.clicked.connect(self.open_file_dialog)

        self.image_label = QLabel()
        self.image_label.setFixedSize(320, 240)
        self.image_label.setStyleSheet("background: #eee; border: 1px solid #ccc; border-radius: 8px;")
        self.image_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(self.image_label)

        # Start detection button
        self.detect_button = QPushButton("Start detecting individual chromosomes")
        self.detect_button.setStyleSheet('''
            QPushButton {
                padding: 12px;
                font-size: 16px;
                background: #27ae60;
                color: white;
                border-radius: 8px;
                transition: background 0.3s, transform 0.2s;
            }
            QPushButton:hover {
                background: #219150;
                font-size: 17px;
            }
        ''')
        self.detect_button.setObjectName("detectButton")
        self.detect_button.setCursor(Qt.PointingHandCursor)
        self.detect_button.clicked.connect(self.run_detection)
        self.detect_button.setEnabled(False)
        left_layout.addWidget(self.detect_button)

        self.validate_button = QPushButton("Validate Classification")
        self.validate_button.setStyleSheet('''
            QPushButton {
                padding: 12px;
                font-size: 16px;
                background: #f39c12;
                color: white;
                border-radius: 8px;
                transition: background 0.3s, transform 0.2s;
            }
            QPushButton:hover {
                background: #d35400;
                font-size: 17px;
            }
        ''')
        self.validate_button.setCursor(Qt.PointingHandCursor)
        self.validate_button.clicked.connect(self.open_validator_dialog)
        self.validate_button.setVisible(False)
        left_layout.addWidget(self.validate_button)

        self.process_images_button = QPushButton("Process Images Again")
        self.process_images_button.setStyleSheet('''
            QPushButton {
                padding: 12px;
                font-size: 16px;
                background: #2980b9;
                color: white;
                border-radius: 8px;
                transition: background 0.3s, transform 0.2s;
            }
            QPushButton:hover {
                background: #1c5d99;
                font-size: 17px;
            }
        ''')
        self.process_images_button.setCursor(Qt.PointingHandCursor)
        self.process_images_button.clicked.connect(self.process_images_again)
        self.process_images_button.setVisible(False)
        left_layout.addWidget(self.process_images_button)

        left_layout.addStretch(1)

        # Center empty panel (expanding)
        center_panel = QWidget()
        center_panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # No content, just takes up space

        # Right result panel (control panel style)
        right_panel = QWidget()
        right_panel.setFixedWidth(500)
        right_panel.setStyleSheet("background: rgba(255,255,255,0.95); border-top-left-radius: 30px; border-bottom-left-radius: 30px;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setAlignment(Qt.AlignTop)
        right_layout.setContentsMargins(30, 30, 30, 30)
        right_layout.setSpacing(20)
        # Result image
        self.result_image_label = ClickableLabel()
        self.result_image_label.setAlignment(Qt.AlignCenter)
        self.result_image_label.setStyleSheet("background: #fff; border-radius: 12px;")
        self.result_image_label.setMinimumSize(320, 240)
        self.result_image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout.addWidget(self.result_image_label)
        self.result_image_label.clicked = self.show_image_popup
        # Draw Bounding Box button
        self.draw_bbox_button = QPushButton("Preview/Add BBox")
        self.draw_bbox_button.setStyleSheet('''
            QPushButton {
                padding: 8px 18px;
                font-size: 14px;
                background: #f39c12;
                color: white;
                border-radius: 8px;
                margin-bottom: 8px;
            }
            QPushButton:hover {
                background: #e67e22;
                font-size: 15px;
            }
        ''')
        self.draw_bbox_button.setCursor(Qt.PointingHandCursor)
        self.draw_bbox_button.clicked.connect(self.open_bbox_popup)
        self.draw_bbox_button.hide()
        right_layout.addWidget(self.draw_bbox_button)
        # Detect Again button
        self.detect_again_button = QPushButton("Detect Again")
        self.detect_again_button.setStyleSheet('''
            QPushButton {
                padding: 8px 18px;
                font-size: 14px;
                background: #2980b9;
                color: white;
                border-radius: 8px;
                margin-bottom: 8px;
            }
            QPushButton:hover {
                background: #1c5d99;
                font-size: 15px;
            }
        ''')
        self.detect_again_button.setCursor(Qt.PointingHandCursor)
        self.detect_again_button.clicked.connect(self.run_manual_detection)
        self.detect_again_button.hide()
        right_layout.addWidget(self.detect_again_button)
        # Result text
        self.result_text_label = QLabel("Result will be shown here.")
        self.result_text_label.setStyleSheet("font-size: 20px; color: #555; margin-top: 20px;")
        self.result_text_label.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        self.result_text_label.setWordWrap(True)
        right_layout.addWidget(self.result_text_label)
        # Terminal output view
        self.terminal_output = QTextEdit()
        self.terminal_output.setReadOnly(True)
        self.terminal_output.setStyleSheet('''
            background: #181818;
            color: #39ff14;
            font-family: Consolas, monospace;
            font-size: 15px;
            border-radius: 8px;
            padding: 10px;
            margin-top: 10px;
        ''')
        self.terminal_output.setMinimumHeight(120)
        right_layout.addWidget(self.terminal_output)

        # Classify button will be created and added after detection
        self.classify_button = None

        # Gallery placeholder (will be filled after classification)
        from chromosome_gallery import ChromosomeGalleryWidget
        self.gallery_widget = None
        self.gallery_container = QWidget()
        self.gallery_layout = QVBoxLayout(self.gallery_container)
        self.gallery_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.addWidget(self.gallery_container)
        # Karyogram button and widget placeholders
        self.generate_karyogram_button = None
        self.karyogram_widget = None
        right_layout.addStretch(1)

        # Generate Denver System Karyogram button
        self.denver_karyo_button = QPushButton("Generate Denver System Karyogram")
        self.denver_karyo_button.setStyleSheet('''
            QPushButton {
                padding: 12px;
                font-size: 16px;
                background: #16a085;
                color: white;
                border-radius: 8px;
                margin-bottom: 8px;
            }
            QPushButton:hover {
                background: #117864;
                font-size: 17px;
            }
        ''')
        self.denver_karyo_button.setCursor(Qt.PointingHandCursor)
        self.denver_karyo_button.clicked.connect(self.show_denver_karyogram)
        self.denver_karyo_button.hide()
        right_layout.addWidget(self.denver_karyo_button)

        # Add panels to main layout: left, center (empty), right
        main_layout.addWidget(left_panel)
        main_layout.addWidget(center_panel)
        main_layout.addWidget(right_panel)

        self.manual_bbox_coords = None

        # Save left_layout for later use
        self.left_layout = left_layout

    def set_background_image(self, image_path):
        try:
            palette = QPalette()
            pixmap = QPixmap(image_path)
            scaled_pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            palette.setBrush(QPalette.Window, QBrush(scaled_pixmap))
            self.setPalette(palette)
        except Exception as e:
            print(f"Error loading background image: {e}")

    def open_file_dialog(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open Image File", "", "Image Files (*.png *.jpg *.bmp)")
        if file_name:
            self.uploaded_image_path = file_name
            pixmap = QPixmap(file_name)
            scaled = pixmap.scaled(self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.image_label.setPixmap(scaled)
            self.detect_button.setEnabled(True)

    def run_detection(self):
        if not self.uploaded_image_path:
            return
        # Show fancy wait dialog
        wait_dialog = FancyWaitDialog(self, max_time_ms=37000)
        wait_dialog.set_message("Please wait until detection is complete")
        wait_dialog.show()
        wait_dialog.set_running(True)
        QApplication.processEvents()
        # Paths
        script_path = os.path.abspath("detect_chromosomes_app.py")
        output_dir = os.path.dirname(self.uploaded_image_path)
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        output_image_path = os.path.join("results", image_name, "full_image_with_boxes_and_contours.png")
        self.full_result_image_path = output_image_path  # <-- Store the path for later use
        command_args = [sys.executable, script_path, "--image", self.uploaded_image_path, "--output", output_dir]

        # QThread for detection
        self.detection_thread = DetectionThread(command_args, output_image_path)
        def on_detection_finished(output):
            # Show result image with fade-in
            if os.path.exists(output_image_path):
                pixmap = QPixmap(output_image_path)
                scaled = pixmap.scaled(self.result_image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.result_image_label.setPixmap(scaled)
                self.result_image_label.setWindowOpacity(0)
                anim = QPropertyAnimation(self.result_image_label, b"windowOpacity")
                anim.setDuration(700)
                anim.setStartValue(0)
                anim.setEndValue(1)
                anim.start(QPropertyAnimation.DeleteWhenStopped)
                self.result_text_label.setText("Detection finished.")
            else:
                self.result_image_label.clear()
                self.result_text_label.setText("Detection finished, but no result image found.")
            self.result_text_label.setWindowOpacity(0)
            anim2 = QPropertyAnimation(self.result_text_label, b"windowOpacity")
            anim2.setDuration(700)
            anim2.setStartValue(0)
            anim2.setEndValue(1)
            anim2.start(QPropertyAnimation.DeleteWhenStopped)
            # Only show user-friendly detection message
            self.terminal_output.setPlainText(
                "Detection completed.\nProceed to classify the detected chromosomes."
            )
            wait_dialog.finish()
            # Create and show classify button if not already present
            if self.classify_button is None:
                self.classify_button = QPushButton("Classify Detected Chromosomes")
                self.classify_button.setStyleSheet('''
                    QPushButton {
                        padding: 12px;
                        font-size: 16px;
                        background: #8e44ad;
                        color: white;
                        border-radius: 8px;
                        transition: background 0.3s, transform 0.2s;
                    }
                    QPushButton:hover {
                        background: #6c3483;
                        font-size: 17px;
                    }
                ''')
                self.classify_button.setCursor(Qt.PointingHandCursor)
                self.classify_button.clicked.connect(self.run_classification)
                # Insert the button just above the gallery container
                right_layout = self.gallery_container.parentWidget().layout()
                idx = right_layout.indexOf(self.gallery_container)
                right_layout.insertWidget(idx, self.classify_button)
            self.classify_button.setVisible(True)
            self.draw_bbox_button.show()
            self.detect_again_button.show()
        self.detection_thread.finished.connect(on_detection_finished)
        self.detection_thread.start()

    def run_classification(self):
        # Show wait dialog
        wait_dialog = FancyWaitDialog(self, max_time_ms=120000)
        wait_dialog.set_message("Please wait until classification is complete")
        wait_dialog.start_countdown(120)  # 120 seconds countdown for classification
        wait_dialog.show()
        wait_dialog.set_running(True)
        QApplication.processEvents()
        # Run the main pipeline in a QThread
        script_path = str(config.DESKTOP_APP_DIR / "main_chromosome_pipeline.py")
        self.classification_thread = ClassificationThread(script_path)
        def on_classification_finished(output):
            print("[DEBUG] Classification finished callback called")
            wait_dialog.finish()
            # Only show user-friendly classification message
            self.terminal_output.setPlainText(
                "Classification completed.\nYou can now visualize the karyotypes.\nIf something feels wrong, you can validate by clicking the button on the left panel.\nDon't forget to press the \"Process Images Again\" button after validation."
            )
            self.show_gallery()
        self.classification_thread.finished.connect(on_classification_finished)
        self.classification_thread.start()

        # After classification is complete:
        self.validate_button.setVisible(True)
        # Optionally hide/disable next workflow buttons until validation is done
        if self.generate_karyogram_button:
            self.generate_karyogram_button.setVisible(False)
        self.denver_karyo_button.setVisible(False)

    def show_gallery(self):
        print("[DEBUG] show_gallery called")
        # Remove old gallery if exists
        if self.gallery_widget is not None:
            print("[DEBUG] Removing old gallery widget")
            self.gallery_layout.removeWidget(self.gallery_widget)
            self.gallery_widget.deleteLater()
            self.gallery_widget = None
        # Remove karyogram button and widget if they exist
        if self.generate_karyogram_button is not None:
            print("[DEBUG] Removing old karyogram button")
            self.gallery_layout.removeWidget(self.generate_karyogram_button)
            self.generate_karyogram_button.deleteLater()
            self.generate_karyogram_button = None
        if self.karyogram_widget is not None:
            print("[DEBUG] Removing old karyogram widget")
            self.gallery_layout.removeWidget(self.karyogram_widget)
            self.karyogram_widget.deleteLater()
            self.karyogram_widget = None

        # Add new gallery
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        image_dir = str(config.DESKTOP_RESULTS_DIR / image_name / "ready_to_display")
        print(f"[DEBUG] Gallery image_dir: {image_dir}")
        
        # Verify directory exists with improved error handling
        if not os.path.exists(image_dir):
            print(f"[ERROR] Gallery directory not found: {image_dir}")
            # Look for similar directories
            results_dir = config.DESKTOP_RESULTS_DIR
            try:
                # Try multiple matching strategies
                similar_dirs = []
                
                # Strategy 1: Exact prefix match (first 8 characters)
                similar_dirs = [d for d in os.listdir(results_dir) if d.startswith(image_name[:8]) and os.path.exists(results_dir / d / "ready_to_display")]
                
                # Strategy 2: If no exact prefix match, try first 6 characters
                if not similar_dirs:
                    similar_dirs = [d for d in os.listdir(results_dir) if d.startswith(image_name[:6]) and os.path.exists(results_dir / d / "ready_to_display")]
                
                # Strategy 3: If still no match, try first 4 characters (S + 3 digits)
                if not similar_dirs:
                    similar_dirs = [d for d in os.listdir(results_dir) if d.startswith(image_name[:4]) and os.path.exists(results_dir / d / "ready_to_display")]
                
                # Strategy 4: If still no match, try substring search
                if not similar_dirs:
                    similar_dirs = [d for d in os.listdir(results_dir) if image_name[:8] in d and os.path.exists(results_dir / d / "ready_to_display")]
                
                if similar_dirs:
                    # Use the first similar directory
                    actual_dir = similar_dirs[0]
                    image_dir = str(results_dir / actual_dir / "ready_to_display")
                    print(f"[INFO] Using similar directory: {actual_dir} (from {len(similar_dirs)} matches)")
                    QMessageBox.information(self, "Directory Found", f"Using similar sample directory: {actual_dir}")
                else:
                    print(f"[DEBUG] Available directories: {[d for d in os.listdir(results_dir) if os.path.isdir(results_dir / d)]}")
                    QMessageBox.warning(self, "Error", f"Gallery directory not found: {image_dir}\nAvailable samples: {', '.join([d for d in os.listdir(results_dir) if os.path.isdir(results_dir / d)])[:100]}...\nPlease ensure classification has completed successfully.")
                    return
            except Exception as e:
                print(f"[ERROR] Failed to search for similar directories: {e}")
                QMessageBox.warning(self, "Error", f"Gallery directory not found: {image_dir}")
                return
        # Create and add gallery widget
        from chromosome_gallery import ChromosomeGalleryWidget
        self.gallery_widget = ChromosomeGalleryWidget(image_dir)
        self.gallery_layout.addWidget(self.gallery_widget)
        print("[DEBUG] Gallery widget added")
        # Force layout update
        self.gallery_widget.show()
        QApplication.processEvents()
        # Add Generate Karyogram button under the gallery
        self.generate_karyogram_button = QPushButton("Generate Karyogram")
        self.generate_karyogram_button.setStyleSheet('''
            QPushButton {
                padding: 12px;
                font-size: 16px;
                background: #e67e22;
                color: white;
                border-radius: 8px;
                transition: background 0.3s, transform 0.2s;
            }
            QPushButton:hover {
                background: #ca6f1e;
                font-size: 17px;
            }
        ''')
        self.generate_karyogram_button.setCursor(Qt.PointingHandCursor)
        self.generate_karyogram_button.clicked.connect(self.show_karyogram)
        self.gallery_layout.addWidget(self.generate_karyogram_button)
        print("[DEBUG] Generate Karyogram button added")
        # Show Denver button if ready_to_display exists
        if os.path.exists(image_dir):
            self.denver_karyo_button.show()
        else:
            self.denver_karyo_button.hide()
        # Force layout update again
        self.generate_karyogram_button.show()
        QApplication.processEvents()

    def show_karyogram(self):
        # Open the karyogram in a new pop-up window
        from PyQt5.QtWidgets import QMainWindow, QScrollArea
        from karyogram_widget import KaryogramWidget

        class KaryogramWindow(QMainWindow):
            def __init__(self, image_dir):
                super().__init__()
                self.setWindowTitle("Karyogram")
                self.resize(1200, 700)
                karyo_widget = KaryogramWidget(image_dir)
                scroll = QScrollArea()
                scroll.setWidgetResizable(True)
                scroll.setWidget(karyo_widget)
                self.setCentralWidget(scroll)

        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        image_dir = str(config.DESKTOP_RESULTS_DIR / image_name / "ready_to_display")
        self.karyo_window = KaryogramWindow(image_dir)
        self.karyo_window.show()

    def show_image_popup(self):
        from PyQt5.QtGui import QPixmap
        if hasattr(self, 'full_result_image_path') and os.path.exists(self.full_result_image_path):
            pixmap = QPixmap(self.full_result_image_path)
        elif self.result_image_label.pixmap():
            pixmap = self.result_image_label.pixmap()
        else:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Full Image View")
        dialog.setModal(True)
        dialog.setAttribute(Qt.WA_DeleteOnClose)
        dialog.setStyleSheet("background: rgba(255,255,255,0.98);")
        vbox = QVBoxLayout(dialog)
        vbox.setContentsMargins(20, 20, 20, 20)
        from PyQt5.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignCenter)
        img_label.setPixmap(pixmap)
        scroll.setWidget(img_label)
        vbox.addWidget(scroll)
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                font-size: 16px;
                background: #e74c3c;
                color: white;
                border-radius: 8px;
                margin-top: 18px;
            }
            QPushButton:hover {
                background: #c0392b;
                font-size: 17px;
            }
        ''')
        close_btn.clicked.connect(dialog.accept)
        vbox.addWidget(close_btn, alignment=Qt.AlignCenter)
        dialog.showFullScreen()
        dialog.exec_()

    def open_bbox_popup(self):
        import json
        print("[DEBUG] open_bbox_popup called")
        
        # Check if we have an uploaded image
        if not self.uploaded_image_path:
            QMessageBox.warning(self, "Error", "No image uploaded. Please upload an image first.")
            print("[DEBUG] No uploaded image path")
            return
        
        # Load the best quality image
        img_source = None
        if hasattr(self, 'full_result_image_path') and os.path.exists(self.full_result_image_path):
            img_source = self.full_result_image_path
            print(f"[DEBUG] Using full_result_image_path: {img_source}")
        elif self.result_image_label.pixmap():
            img_source = self.result_image_label.pixmap()
            print("[DEBUG] Using result_image_label pixmap")
        else:
            QMessageBox.warning(self, "Error", "No detection result image available. Please run detection first.")
            print("[DEBUG] No image source available")
            return
        
        # Load existing bboxes if present
        initial_bboxes = None
        if self.uploaded_image_path:
            image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
            json_path = str(config.DESKTOP_RESULTS_DIR / image_name / "manual_bboxes.json")
            print(f"[DEBUG] Checking for existing bboxes at: {json_path}")
            if os.path.exists(json_path):
                with open(json_path, "r") as f:
                    initial_bboxes = json.load(f)
                print(f"[DEBUG] Loaded {len(initial_bboxes)} existing bboxes")
        
        try:
            print("[DEBUG] Creating BoundingBoxDialog...")
            dialog = BoundingBoxDialog(img_source, self, initial_bboxes=initial_bboxes)
            print("[DEBUG] Dialog created, executing...")
            bboxes = dialog.exec_and_get_bbox()
            print(f"[DEBUG] Dialog returned {len(bboxes) if bboxes else 0} bboxes")
            
            if bboxes:
                self.manual_bbox_coords = bboxes
                # Save to JSON file in results/<image_name>/manual_bboxes.json
                if self.uploaded_image_path:
                    image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
                    results_dir = config.DESKTOP_RESULTS_DIR / image_name
                    results_dir.mkdir(parents=True, exist_ok=True)
                    json_path = str(results_dir / "manual_bboxes.json")
                    with open(json_path, "w") as f:
                        json.dump(bboxes, f)
                    print(f"[DEBUG] Saved bboxes to: {json_path}")
                    QMessageBox.information(self, "Success", f"Saved {len(bboxes)} bounding boxes successfully!")
            else:
                self.manual_bbox_coords = None
                print("[DEBUG] No bboxes to save")
                
        except Exception as e:
            print(f"[ERROR] Exception in bbox popup: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to open bounding box editor: {str(e)}")

    def run_manual_detection(self):
        # Read the manual_bboxes.json file and call the detection script with --bboxes argument
        if not self.uploaded_image_path:
            QMessageBox.warning(self, "Error", "No image uploaded.")
            return
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        json_path = str(config.DESKTOP_RESULTS_DIR / image_name / "manual_bboxes.json")
        if not os.path.exists(json_path):
            QMessageBox.warning(self, "Error", "No manual bounding boxes found. Please add and save bounding boxes first.")
            return
        script_path = str(config.DESKTOP_APP_DIR / "detect_chromosomes_app.py")
        command_args = [sys.executable, script_path, "--image", self.uploaded_image_path, "--bboxes", json_path]
        # Optionally, show a wait dialog
        wait_dialog = FancyWaitDialog(self, max_time_ms=37000)
        wait_dialog.set_message("Running manual detection on selected regions...")
        wait_dialog.show()
        wait_dialog.set_running(True)
        QApplication.processEvents()
        # Run detection in a thread
        self.detection_thread = DetectionThread(command_args, None)
        def on_manual_detection_finished(output):
            wait_dialog.finish()
            QMessageBox.information(self, "Manual Detection", "Manual detection finished. Check results directory for outputs.")
        self.detection_thread.finished.connect(on_manual_detection_finished)
        self.detection_thread.start()

    def show_denver_karyogram(self):
        # Placeholder: will call generate_denver_karyogram_grid.py
        import subprocess, sys, os
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        image_dir = str(config.DESKTOP_RESULTS_DIR / image_name / "ready_to_display")
        script_path = str(config.DESKTOP_APP_DIR / "generate_denver_karyogram_grid.py")
        # For now, just call the script (to be implemented)
        subprocess.Popen([sys.executable, script_path, "--image_dir", image_dir])

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            # Return to login window
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()
        else:
            super().keyPressEvent(event)

    def open_validator_dialog(self):
        # Determine the correct folder and model path
        # Example: results/<image_name>/classified_ready_to_make_transparent
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        folder_path = str(config.DESKTOP_RESULTS_DIR / image_name / "classified_ready_to_make_transparent")
        model_path = str(config.CHROMOSOME_RANDOM_FOREST_PKL)
        self.validator_dialog = ValidatorDialog(folder_path, model_path, self)
        self.validator_dialog.validation_complete.connect(self.on_validation_complete)
        self.validator_dialog.exec_()

    def on_validation_complete(self, results, report_path):
        # After validation and make_transparent, show the process images button and hide karyogram buttons
        self.validate_button.setVisible(False)
        self.process_images_button.setVisible(True)
        if self.generate_karyogram_button:
            self.generate_karyogram_button.setVisible(False)
        self.denver_karyo_button.setVisible(False)
        self.show_gallery()

    def process_images_again(self):
        import subprocess, sys, os, shutil
        # Get current sample's paths
        image_name = os.path.splitext(os.path.basename(self.uploaded_image_path))[0]
        input_dir = str(config.DESKTOP_RESULTS_DIR / image_name / "classified_ready_to_make_transparent")
        output_dir = str(config.DESKTOP_RESULTS_DIR / image_name / "ready_to_display")
        
        # Clear the output_dir before processing
        if os.path.exists(output_dir):
            for root, dirs, files in os.walk(output_dir, topdown=False):
                for name in files:
                    os.remove(os.path.join(root, name))
                for name in dirs:
                    shutil.rmtree(os.path.join(root, name))
        
        # Run make_transparent.py with specific directories
        script_path = str(config.DESKTOP_APP_DIR / "make_transparent.py")
        subprocess.run([sys.executable, script_path, "--input_dir", input_dir, "--output_dir", output_dir])
        
        # After processing, show/enable karyogram buttons
        if self.generate_karyogram_button:
            self.generate_karyogram_button.setVisible(True)
        self.denver_karyo_button.setVisible(True)
        self.process_images_button.setVisible(False)
        # Refresh the gallery to show new transparent images
        self.show_gallery()
        # Show popup to inform user
        QMessageBox.information(self, "Processing Complete", "Transparent images have been updated and are ready for display.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_()) 