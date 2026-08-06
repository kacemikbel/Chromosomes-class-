from PyQt5.QtWidgets import QDialog, QVBoxLayout, QScrollArea, QLabel, QPushButton
from PyQt5.QtGui import QPixmap, QPainter, QPen
from PyQt5.QtCore import Qt, QRect

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class BoundingBoxDialog(QDialog):
    def __init__(self, image_path_or_pixmap, parent=None, initial_bboxes=None):
        super().__init__(parent)
        self.setWindowTitle("Add Bounding Box")
        self.setModal(True)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setStyleSheet("background: rgba(255,255,255,0.98);")
        vbox = QVBoxLayout(self)
        vbox.setContentsMargins(20, 20, 20, 20)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        if isinstance(image_path_or_pixmap, str):
            pixmap = QPixmap(image_path_or_pixmap)
        else:
            pixmap = image_path_or_pixmap
        self.bbox_label = _BBoxLabel(pixmap, initial_bboxes)
        scroll.setWidget(self.bbox_label)
        vbox.addWidget(scroll)
        save_btn = QPushButton("Save BBoxes")
        save_btn.setStyleSheet('''
            QPushButton {
                padding: 10px 24px;
                font-size: 16px;
                background: #27ae60;
                color: white;
                border-radius: 8px;
                margin-top: 18px;
            }
            QPushButton:hover {
                background: #219150;
                font-size: 17px;
                transform: scale(1.04);
            }
        ''')
        save_btn.clicked.connect(self.accept)
        vbox.addWidget(save_btn, alignment=Qt.AlignCenter)
        # Clear BBoxes button
        clear_btn = QPushButton("Clear BBoxes")
        clear_btn.setStyleSheet('''
            QPushButton {
                padding: 8px 18px;
                font-size: 14px;
                background: #e74c3c;
                color: white;
                border-radius: 8px;
                margin-top: 8px;
            }
            QPushButton:hover {
                background: #c0392b;
                font-size: 15px;
                transform: scale(1.04);
            }
        ''')
        def clear_bboxes():
            self.bbox_label.clear_bboxes()
        clear_btn.clicked.connect(clear_bboxes)
        vbox.addWidget(clear_btn, alignment=Qt.AlignCenter)
        self.setMinimumSize(900, 900)
        self.bbox_coords = None

    def exec_and_get_bbox(self):
        self.exec_()
        # Return a list of all bounding boxes
        return self.bbox_label.get_all_bboxes()

class _BBoxLabel(QLabel):
    def __init__(self, pixmap, initial_bboxes=None, parent=None):
        super().__init__(parent)
        self.setPixmap(pixmap)
        self.setAlignment(Qt.AlignCenter)
        self.drawing = False
        self.start_point = None
        self.end_point = None
        self.bbox_rect = None
        self.bboxes = []  # Store all bounding boxes as (QPoint, QPoint)
        self.setCursor(Qt.CrossCursor)
        # Load initial bboxes if provided
        if initial_bboxes:
            for x_min, y_min, x_max, y_max in initial_bboxes:
                from PyQt5.QtCore import QPoint
                self.bboxes.append((QPoint(x_min, y_min), QPoint(x_max, y_max)))
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.start_point = event.pos()
            self.end_point = event.pos()
            self.bbox_rect = None
            self.update()
    def mouseMoveEvent(self, event):
        if self.drawing:
            self.end_point = event.pos()
            self.update()
    def mouseReleaseEvent(self, event):
        if self.drawing:
            self.drawing = False
            self.end_point = event.pos()
            self.bbox_rect = (self.start_point, self.end_point)
            # Save the new bbox
            self.bboxes.append((self.start_point, self.end_point))
            self.bbox_rect = None
            self.update()
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        pen = QPen(Qt.red, 2, Qt.DashLine)
        painter.setPen(pen)
        # Draw all saved bboxes
        for p1, p2 in self.bboxes:
            rect = QRect(p1, p2)
            painter.drawRect(rect)
        # Draw the current bbox being drawn
        if self.drawing and self.start_point and self.end_point:
            rect = QRect(self.start_point, self.end_point)
            painter.drawRect(rect)
    def get_all_bboxes(self):
        # Return all bounding boxes as (x_min, y_min, x_max, y_max)
        result = []
        for p1, p2 in self.bboxes:
            x1, y1 = p1.x(), p1.y()
            x2, y2 = p2.x(), p2.y()
            x_min, x_max = sorted([x1, x2])
            y_min, y_max = sorted([y1, y2])
            result.append((x_min, y_min, x_max, y_max))
        return result
    def clear_bboxes(self):
        self.bboxes = []
        self.update() 