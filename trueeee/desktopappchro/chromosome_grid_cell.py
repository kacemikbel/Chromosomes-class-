from PyQt5.QtWidgets import QLabel
from PyQt5.QtGui import QPixmap, QTransform, QDrag
from PyQt5.QtCore import Qt, QMimeData, pyqtSignal

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class ChromosomeGridCell(QLabel):
    selected = pyqtSignal(object)
    def __init__(self, row, col, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.row = row
        self.col = col
        self.img_path = None
        self.angle = 0
        self.scale_factor = 1.0
        self.mirrored = False
        self.pixmap_orig = None
        self.is_empty = True
        self.setAcceptDrops(True)
        self.setFixedSize(72, 144)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background: transparent; border: none;")
        self.set_empty()
    def set_empty(self):
        self.clear()
        self.img_path = None
        self.pixmap_orig = None
        self.angle = 0
        self.scale_factor = 1.0
        self.mirrored = False
        self.is_empty = True
        self.setText('<div style="font-size:32px; color:#bbb;">&middot;</div>')
        self.setStyleSheet("background: transparent; border: none;")
    def set_chromosome(self, img_path, pixmap=None, angle=0, scale_factor=1.0, mirrored=False):
        self.img_path = img_path
        self.angle = angle
        self.scale_factor = scale_factor
        self.mirrored = mirrored
        if pixmap is None:
            pixmap = QPixmap(img_path)
        self.pixmap_orig = pixmap
        self.is_empty = False
        self.apply_transform()
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.selected.emit(self)
        super().mousePressEvent(event)
        # Add border only when selected
        self.setStyleSheet("background: transparent; border: 2px solid #e67e22; border-radius: 8px;")
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.pixmap() is not None and not self.is_empty:
            drag = QDrag(self)
            mime = QMimeData()
            # Encode all state in mime data
            mime.setText(self.img_path or "")
            drag.setMimeData(mime)
            drag.setPixmap(self.pixmap())
            drag.setHotSpot(event.pos())
            drag.exec_(Qt.MoveAction)
    def dragEnterEvent(self, event):
        event.acceptProposedAction()
    def dragMoveEvent(self, event):
        event.acceptProposedAction()
    def dropEvent(self, event):
        img_path = event.mimeData().text()
        if img_path:
            self.parentWidget().parentWidget().handle_grid_drop(self, img_path)
        event.acceptProposedAction()
    def apply_transform(self):
        if self.pixmap_orig is None:
            return
        pixmap = self.pixmap_orig
        w = int(pixmap.width() * self.scale_factor)
        h = int(pixmap.height() * self.scale_factor)
        if w < 1 or h < 1:
            w, h = 1, 1
        scaled = pixmap.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        if self.mirrored:
            scaled = scaled.transformed(QTransform().scale(-1, 1))
        if self.angle != 0:
            transform = QTransform().rotate(self.angle)
            scaled = scaled.transformed(transform, Qt.SmoothTransformation)
        self.setPixmap(scaled) 