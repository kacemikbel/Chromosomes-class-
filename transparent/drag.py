import sys
import os
from PyQt5.QtWidgets import (
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

    QApplication, QGraphicsScene, QGraphicsView, QGraphicsPixmapItem, QMainWindow
)
from PyQt5.QtGui import QPixmap, QTransform, QPainter
from PyQt5.QtCore import Qt

class ChromosomeViewer(QMainWindow):
    def __init__(self, image_path):
        super().__init__()
        self.setWindowTitle("Chromosome Viewer - Drag, Rotate, Mirror")

        # Graphics scene and view
        self.scene = QGraphicsScene()
        self.view = QGraphicsView(self.scene)
        self.setCentralWidget(self.view)

        # Load the image
        pixmap = QPixmap(image_path)
        self.chromosome_item = QGraphicsPixmapItem(pixmap)
        self.chromosome_item.setFlags(
            QGraphicsPixmapItem.ItemIsMovable |
            QGraphicsPixmapItem.ItemIsSelectable |
            QGraphicsPixmapItem.ItemIsFocusable
        )

        # Set center of rotation
        center = self.chromosome_item.boundingRect().center()
        self.chromosome_item.setTransformOriginPoint(center)

        # Add item to scene and center it
        self.scene.addItem(self.chromosome_item)
        self.chromosome_item.setPos(-center)

        # Enable antialiasing
        self.view.setRenderHints(self.view.renderHints() | QPainter.Antialiasing)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Q:
            self.rotate_item(-5)
        elif event.key() == Qt.Key_E:
            self.rotate_item(5)
        elif event.key() == Qt.Key_M:
            self.mirror_chromosome()

    def rotate_item(self, angle):
        current_angle = self.chromosome_item.rotation()
        self.chromosome_item.setRotation(current_angle + angle)

    def mirror_chromosome(self):
        current_transform = self.chromosome_item.transform()
        mirror = QTransform().scale(-1, 1)
        self.chromosome_item.setTransform(current_transform * mirror)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    viewer = ChromosomeViewer("chromosome_transparent_fixed.png")  # Replace with your image path
    viewer.resize(800, 800)
    viewer.show()
    sys.exit(app.exec_())
