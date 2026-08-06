import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QGraphicsItem, QVBoxLayout, QWidget, QLabel, QPushButton, QFileDialog, QHBoxLayout, QMenu
from PyQt5.QtGui import QPixmap, QTransform, QCursor, QPainter
from PyQt5.QtCore import Qt, QPointF, QRectF
from chromosome_inspector import ChromosomeInspector

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

denver_groups = {
    "A": ["1", "2", "3"],
    "B": ["4", "5"],
    "C": ["6", "7", "8", "9", "10", "11", "12", "X"],
    "D": ["13", "14", "15"],
    "E": ["16", "17", "18"],
    "F": ["19", "20"],
    "G": ["21", "22", "Y"]
}

class ChromosomeGraphicsItem(QGraphicsPixmapItem):
    def __init__(self, img_path, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.img_path = img_path
        self._load_image()
        self.setFlags(
            QGraphicsItem.ItemIsMovable |
            QGraphicsItem.ItemIsSelectable |
            QGraphicsItem.ItemIsFocusable |
            QGraphicsItem.ItemSendsGeometryChanges
        )
        self.setAcceptHoverEvents(True)
        self.setTransformationMode(Qt.SmoothTransformation)
        self.setCursor(QCursor(Qt.OpenHandCursor))
        self.setZValue(1)
        self.setScale(1.0)
        self.setRotation(0)
        center = self.pixmap().rect().center()
        self.setTransformOriginPoint(center)
        # Keep reference to inspector
        self.inspector = None
    def _load_image(self):
        pixmap = QPixmap(self.img_path)
        if not pixmap.isNull():
            self.setPixmap(pixmap)
            center = pixmap.rect().center()
            self.setTransformOriginPoint(center)
    def mouseDoubleClickEvent(self, event):
        self.setRotation(self.rotation() + 90)
        super().mouseDoubleClickEvent(event)
    def wheelEvent(self, event):
        if event.modifiers() & Qt.ControlModifier:
            factor = 1.1 if event.angleDelta().y() > 0 else 0.9
            self.setScale(self.scale() * factor)
        else:
            super().wheelEvent(event)
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.setSelected(True)
        super().mousePressEvent(event)
    def contextMenuEvent(self, event):
        menu = QMenu()
        edit_action = menu.addAction("Edit in Inspector")
        action = menu.exec_(event.screenPos())
        if action == edit_action:
            # Create and show inspector as a modal dialog
            self.inspector = ChromosomeInspector(self.img_path)
            self.inspector.setWindowModality(Qt.ApplicationModal)
            self.inspector.show()

class DenverKaryogramView(QGraphicsView):
    def __init__(self, image_dir, parent=None):
        super().__init__(parent)
        self.setRenderHints(self.renderHints() | QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.NoDrag)
        self.setBackgroundBrush(Qt.white)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.image_dir = image_dir
        self.setSceneRect(0, 0, 1800, 900)
        self.selected_item = None
        self._populate_grid()
    def _populate_grid(self):
        y_offset = 60
        x_label = 40
        x_start = 180
        y_gap = 120
        x_gap = 90
        label_font = QApplication.font()
        label_font.setPointSize(18)
        for group_idx, (group, chroms) in enumerate(denver_groups.items()):
            y = y_offset + group_idx * y_gap
            # Group label
            label = self.scene.addText(f"Group {group}:")
            label.setDefaultTextColor(Qt.darkBlue)
            label.setFont(label_font)
            label.setPos(x_label, y + 30)
            # Chromosome images
            x = x_start
            for chrom in chroms:
                chrom_dir = os.path.join(self.image_dir, chrom)
                if not os.path.isdir(chrom_dir):
                    continue
                imgs = [os.path.join(chrom_dir, f) for f in os.listdir(chrom_dir) if f.endswith('_transparent.png')]
                imgs = sorted(imgs)
                for img_path in imgs:
                    item = ChromosomeGraphicsItem(img_path)
                    item.setPos(x, y)
                    self.scene.addItem(item)
                    x += x_gap
    def keyPressEvent(self, event):
        item = self.scene.focusItem() or self.selected_item
        if item and isinstance(item, ChromosomeGraphicsItem):
            if event.key() == Qt.Key_Q:
                item.setRotation(item.rotation() - 5)
            elif event.key() == Qt.Key_E:
                item.setRotation(item.rotation() + 5)
            elif event.key() == Qt.Key_M:
                s = item.scale()
                item.setScale(-s if s > 0 else abs(s))
            elif event.key() in (Qt.Key_Plus, Qt.Key_Equal):
                item.setScale(item.scale() * 1.1)
            elif event.key() == Qt.Key_Minus:
                item.setScale(item.scale() * 0.9)
        else:
            super().keyPressEvent(event)
    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        item = self.itemAt(event.pos())
        if isinstance(item, ChromosomeGraphicsItem):
            self.selected_item = item
            item.setFocus()

class DenverKaryogramWidget(QWidget):
    def __init__(self, image_dir, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        guide = QLabel(
            "<b>Denver System Karyogram:</b> Drag, rotate (double-click), mirror (M), scale (+/-), export as PNG."
        )
        guide.setAlignment(Qt.AlignCenter)
        guide.setStyleSheet("font-size: 15px; color: #333; background: #f8f8ff; border: 1px solid #ccc; border-radius: 10px; padding: 12px 18px 12px 18px;")
        layout.addWidget(guide)
        self.graphics_view = DenverKaryogramView(image_dir)
        layout.addWidget(self.graphics_view)
        export_btn = QPushButton("Export PNG")
        export_btn.setStyleSheet('''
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
        export_btn.setCursor(Qt.PointingHandCursor)
        export_btn.clicked.connect(self.export_png)
        layout.addWidget(export_btn)
    def export_png(self):
        scene = self.graphics_view.scene
        rect = scene.itemsBoundingRect().toRect()
        pixmap = QPixmap(rect.size())
        pixmap.fill(Qt.white)
        painter = QPainter(pixmap)
        scene.render(painter, target=QRectF(pixmap.rect()), source=QRectF(rect))
        painter.end()
        path, _ = QFileDialog.getSaveFileName(self, "Export Denver Karyogram as PNG", "denver_karyogram.png", "PNG Files (*.png)")
        if path:
            pixmap.save(path, "PNG")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--image_dir", type=str, required=True, help="Path to ready_to_display directory")
    args = parser.parse_args()
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Denver System Karyogram")
    window.resize(1800, 900)
    karyo_widget = DenverKaryogramWidget(args.image_dir)
    window.setCentralWidget(karyo_widget)
    window.show()
    sys.exit(app.exec_()) 