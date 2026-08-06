from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QScrollArea, QSizePolicy, QFrame
from PyQt5.QtGui import QPixmap, QDrag
from PyQt5.QtCore import Qt, QMimeData, pyqtSignal

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class GalleryDraggableLabel(QLabel):
    drag_started = pyqtSignal(str)
    def __init__(self, chrom, img_path, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.chrom = chrom
        self.img_path = img_path
        self.setFixedSize(64, 128)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background: #fff; border: 1px solid #bbb; border-radius: 8px;")
        pixmap = QPixmap(img_path)
        if not pixmap.isNull():
            self.setPixmap(pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.setCursor(Qt.OpenHandCursor)
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(self.img_path)
            drag.setMimeData(mime)
            drag.setPixmap(self.pixmap())
            drag.setHotSpot(event.pos())
            drag.exec_(Qt.MoveAction)
            self.drag_started.emit(self.img_path)

class ChromosomeGalleryPanel(QWidget):
    def __init__(self, gallery_images, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(8)
        self.title = QLabel("<b>Unplaced Chromosomes</b>")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; color: #8e44ad; margin-bottom: 8px;")
        self.layout.addWidget(self.title)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.content = QWidget()
        self.vbox = QVBoxLayout(self.content)
        self.vbox.setAlignment(Qt.AlignTop)
        self.vbox.setSpacing(12)
        self.scroll.setWidget(self.content)
        self.layout.addWidget(self.scroll)
        self.layout.addStretch(1)
        self.update_images(gallery_images)

    def update_images(self, gallery_images):
        # Remove all widgets from vbox
        while self.vbox.count():
            item = self.vbox.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        # Add new images
        for chrom, img_path in gallery_images:
            label = GalleryDraggableLabel(chrom, img_path)
            self.vbox.addWidget(label)
            name_label = QLabel(chrom)
            name_label.setAlignment(Qt.AlignHCenter)
            name_label.setStyleSheet("font-size: 14px; color: #8e44ad; margin-bottom: 8px;")
            self.vbox.addWidget(name_label)
        self.vbox.addStretch(1) 