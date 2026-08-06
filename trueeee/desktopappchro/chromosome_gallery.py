import os
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QScrollArea, QSizePolicy
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import config

class ChromosomeGalleryWidget(QWidget):
    def __init__(self, image_dir, parent=None):
        super().__init__(parent)
        self.image_dir = image_dir
        self.setLayout(self._build_gallery_layout())

    def _build_gallery_layout(self):
        hbox = QHBoxLayout()
        hbox.setSpacing(18)
        hbox.setAlignment(Qt.AlignLeft)
        # Recursively find all transparent chromosome images
        for root, dirs, files in os.walk(self.image_dir):
            for file in files:
                if file.endswith('_transparent.png'):
                    img_path = os.path.join(root, file)
                    chrom_name = os.path.splitext(file)[0].replace('_transparent', '')
                    cell = self._make_gallery_cell(img_path, chrom_name)
                    hbox.addWidget(cell)
        hbox.addStretch(1)
        wrapper = QWidget()
        wrapper.setLayout(hbox)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(wrapper)
        vbox = QVBoxLayout()
        vbox.addWidget(scroll)
        return vbox

    def _make_gallery_cell(self, img_path, chrom_name):
        vbox = QVBoxLayout()
        vbox.setAlignment(Qt.AlignHCenter)
        label = QLabel()
        label.setFixedSize(64, 128)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("background: transparent; border: none;")
        pixmap = QPixmap(img_path)
        if not pixmap.isNull():
            label.setPixmap(pixmap.scaled(label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        name_label = QLabel(chrom_name)
        name_label.setAlignment(Qt.AlignHCenter)
        name_label.setStyleSheet("font-size: 14px; margin-top: 2px;")
        vbox.addWidget(label)
        vbox.addWidget(name_label)
        cell_widget = QWidget()
        cell_widget.setLayout(vbox)
        return cell_widget

if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication, QMainWindow
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Chromosome Gallery Test")
    window.resize(1200, 300)
    image_dir = r"C:/Users/safwe/Desktop/desktopappchro/transparent_chromosomes"
    gallery_widget = ChromosomeGalleryWidget(image_dir)
    window.setCentralWidget(gallery_widget)
    window.show()
    sys.exit(app.exec_()) 