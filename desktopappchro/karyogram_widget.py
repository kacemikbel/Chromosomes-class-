import os
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem, QLabel, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QGraphicsItem, QApplication, QMainWindow, QScrollArea, QPushButton, QFileDialog, QMenu
from PyQt5.QtGui import QPixmap, QTransform, QCursor, QPainter, QDrag, QIcon
from PyQt5.QtCore import Qt, QPointF, QMimeData, QSize, QRectF, QTimer

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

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
        # Set rotation center to pixmap center
        center = self.pixmap().rect().center()
        self.setTransformOriginPoint(center)
        # Keep reference to inspector
        self.inspector = None

    def _load_image(self):
        pixmap = QPixmap(self.img_path)
        if not pixmap.isNull():
            self.setPixmap(pixmap)
            # Set rotation center to pixmap center
            center = pixmap.rect().center()
            self.setTransformOriginPoint(center)

    def mouseDoubleClickEvent(self, event):
        # Double-click to rotate 90 degrees
        self.setRotation(self.rotation() + 90)
        super().mouseDoubleClickEvent(event)

    def wheelEvent(self, event):
        # Ctrl+wheel to scale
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
        from chromosome_inspector import ChromosomeInspector
        menu = QMenu()
        edit_action = menu.addAction("Edit in Inspector")
        action = menu.exec_(event.screenPos())
        if action == edit_action:
            # Create and show inspector as a modal dialog
            self.inspector = ChromosomeInspector(self.img_path)
            self.inspector.setWindowModality(Qt.ApplicationModal)
            self.inspector.show()

class UnplacedPanel(QListWidget):
    def __init__(self, unplaced_imgs):
        super().__init__()
        self.setAcceptDrops(True)
        self.setDragEnabled(True)
        self.setViewMode(QListWidget.IconMode)
        self.setIconSize(QSize(64, 128))
        self.setSpacing(12)
        self.setFixedWidth(120)
        self._load_images(unplaced_imgs)

    def _load_images(self, unplaced_imgs):
        for img_path in unplaced_imgs:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, img_path)
            # Load image in background
            QTimer.singleShot(0, lambda p=img_path, i=item: self._set_item_icon(p, i))
            self.addItem(item)

    def _set_item_icon(self, img_path, item):
        pixmap = QPixmap(img_path)
        if not pixmap.isNull():
            item.setIcon(QIcon(pixmap))
            item.setText(os.path.basename(img_path))

    def startDrag(self, supportedActions):
        item = self.currentItem()
        if item:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(item.data(Qt.UserRole))
            drag.setMimeData(mime)
            pixmap = QPixmap(item.data(Qt.UserRole))
            if not pixmap.isNull():
                drag.setPixmap(pixmap)
            drag.exec_(Qt.MoveAction)

    def dragEnterEvent(self, event):
        event.acceptProposedAction()

    def dragMoveEvent(self, event):
        event.acceptProposedAction()

    def dropEvent(self, event):
        img_path = event.mimeData().text()
        if img_path:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, img_path)
            QTimer.singleShot(0, lambda p=img_path, i=item: self._set_item_icon(p, i))
            self.addItem(item)
        event.acceptProposedAction()

class KaryogramGraphicsView(QGraphicsView):
    def __init__(self, image_dir, unplaced_panel, parent=None):
        super().__init__(parent)
        self.setRenderHints(self.renderHints() | QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.NoDrag)  # Allow free movement, not rubber band
        self.setBackgroundBrush(Qt.white)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.selected_item = None
        self.unplaced_panel = unplaced_panel
        self.mouse_pos = QPointF(-1, -1)  # For crosshair
        self.grid_rect = None  # Will store the grid bounding box
        self.image_dir = image_dir
        self.setSceneRect(0, 0, 1600, 900)  # Larger scene for more free movement
        self.setAcceptDrops(True)
        # Load karyogram in background
        QTimer.singleShot(0, self.auto_grid_chromosomes)

    def auto_grid_chromosomes(self):
        # Classic karyogram box: 4 rows, 6 columns, fixed slots for 1-22, X, Y
        grid_slots = [
            ['1', '2', '3', '4', '5', '6'],
            ['7', '8', '9', '10', '11', '12'],
            ['13', '14', '15', '16', '17', '18'],
            ['19', '20', '21', '22', 'X', 'Y']
        ]
        chrom_dict = {}
        unplaced_imgs = []
        for chrom_folder in sorted(os.listdir(self.image_dir), key=lambda x: (x.isdigit(), x)):
            chrom_dir = os.path.join(self.image_dir, chrom_folder)
            if not os.path.isdir(chrom_dir):
                continue
            imgs = [os.path.join(chrom_dir, f) for f in os.listdir(chrom_dir) if f.endswith('_transparent.png')]
            if len(imgs) > 2:
                unplaced_imgs.extend(imgs)
                imgs = []
            elif 0 < len(imgs) <= 2:
                chrom_dict[chrom_folder] = sorted(imgs)
        # Grid layout params
        n_cols = 6
        n_rows = 4
        xgap, ygap = 140, 150
        pair_gap = 36
        grid_width = n_cols * (2 * pair_gap + xgap)
        grid_height = n_rows * ygap
        scene_w, scene_h = 1600, 900
        x0 = (scene_w - grid_width) // 2 + 60
        y0 = (scene_h - grid_height) // 2 + 40
        # Store grid bounding box for the exportable rectangle
        grid_left = x0 - 40
        grid_top = y0 - 40
        grid_right = x0 + grid_width + 40
        grid_bottom = y0 + grid_height + 60
        self.grid_rect = QRectF(grid_left, grid_top, grid_right - grid_left, grid_bottom - grid_top)
        for row_idx, row in enumerate(grid_slots):
            for col_idx, chrom in enumerate(row):
                imgs = chrom_dict.get(chrom, [])
                items = []
                pair_centers = []
                for i, img_path in enumerate(imgs[:2]):
                    item = ChromosomeGraphicsItem(img_path)
                    # Center the pair in the cell
                    cell_x = x0 + col_idx * (xgap + 2 * pair_gap)
                    xpos = cell_x + i * pair_gap
                    item.setPos(xpos, y0 + row_idx * ygap)
                    self.scene.addItem(item)
                    items.append(item)
                    # For label centering
                    pair_centers.append(xpos + item.pixmap().width() / 2)
                # Add label under the pair, centered between the two images (or under the single image)
                label = self.scene.addText(chrom)
                label.setDefaultTextColor(Qt.black)
                label.setFont(QApplication.font())
                if pair_centers:
                    label_center = sum(pair_centers) / len(pair_centers)
                else:
                    # Center in cell if no image
                    cell_x = x0 + col_idx * (xgap + 2 * pair_gap)
                    label_center = cell_x + pair_gap
                label.setPos(label_center - label.boundingRect().width() / 2, y0 + row_idx * ygap + 90)
        # Add unplaced images to the panel
        self.unplaced_panel.clear()
        for img_path in unplaced_imgs:
            item = QListWidgetItem(QIcon(img_path), os.path.basename(img_path))
            item.setData(Qt.UserRole, img_path)
            self.unplaced_panel.addItem(item)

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

    def dragEnterEvent(self, event):
        event.acceptProposedAction()

    def dragMoveEvent(self, event):
        event.acceptProposedAction()

    def dropEvent(self, event):
        img_path = event.mimeData().text()
        if img_path:
            item = ChromosomeGraphicsItem(img_path)
            item.setPos(self.mapToScene(event.pos()))
            self.scene.addItem(item)
            # Remove from unplaced panel if present
            for i in range(self.unplaced_panel.count()):
                if self.unplaced_panel.item(i).data(Qt.UserRole) == img_path:
                    self.unplaced_panel.takeItem(i)
                    break
        event.acceptProposedAction()

    def mouseMoveEvent(self, event):
        self.mouse_pos = self.mapToScene(event.pos())
        self.viewport().update()  # Trigger redraw for crosshair
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        self.mouse_pos = QPointF(-1, -1)
        self.viewport().update()
        super().leaveEvent(event)

    def drawForeground(self, painter, rect):
        # Draw the grid box first
        if self.grid_rect:
            pen = painter.pen()
            pen.setColor(Qt.black)
            pen.setWidth(2)
            pen.setStyle(Qt.SolidLine)
            painter.setPen(pen)
            painter.setBrush(Qt.NoBrush)
            painter.drawRect(self.grid_rect)
        # Then draw crosshair and coordinates
        super().drawForeground(painter, rect)
        if self.mouse_pos.x() >= 0 and self.mouse_pos.y() >= 0:
            pen = painter.pen()
            pen.setColor(Qt.gray)
            pen.setStyle(Qt.DashLine)
            painter.setPen(pen)
            mx, my = int(self.mouse_pos.x()), int(self.mouse_pos.y())
            painter.drawLine(mx, int(rect.top()), mx, int(rect.bottom()))
            painter.drawLine(int(rect.left()), my, int(rect.right()), my)
            painter.setPen(Qt.darkBlue)
            coord_text = f"({mx}, {my})"
            painter.drawText(mx + 8, my - 8, coord_text)

class KaryogramWidget(QWidget):
    def __init__(self, image_dir, parent=None):
        super().__init__(parent)
        self.image_dir = image_dir
        layout = QVBoxLayout(self)
        hbox = QHBoxLayout()
        # Unplaced panel
        self.unplaced_panel = UnplacedPanel([])
        hbox.addWidget(self.unplaced_panel)
        # Karyogram view
        vbox = QVBoxLayout()
        self.graphics_view = KaryogramGraphicsView(image_dir, self.unplaced_panel)
        vbox.addWidget(self.graphics_view)
        hbox.addLayout(vbox)
        layout.addLayout(hbox)
        # Guide panel at the bottom
        guide = QLabel(
            "<b>Controls:</b> Q/E: Rotate | M: Mirror | +/-: Scale | Drag: Move | Double-click: 90° Rotate | Drag from left: Add | Drag to left: Remove"
        )
        guide.setAlignment(Qt.AlignCenter)
        guide.setStyleSheet("font-size: 15px; color: #333; background: #f8f8ff; border: 1px solid #ccc; border-radius: 10px; padding: 12px 18px 12px 18px;")
        layout.addWidget(guide)
        # Export button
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
        rect = self.graphics_view.grid_rect.toRect()  # Export only the grid area
        pixmap = QPixmap(rect.size())
        pixmap.fill(Qt.white)
        painter = QPainter(pixmap)
        # Use QRectF for both target and source
        self.graphics_view.scene.render(
            painter,
            target=QRectF(pixmap.rect()),
            source=QRectF(rect)
        )
        painter.end()
        path, _ = QFileDialog.getSaveFileName(self, "Export Karyogram as PNG", "karyogram.png", "PNG Files (*.png)")
        if path:
            pixmap.save(path, "PNG")

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Karyogram Test")
    window.resize(1200, 700)
    image_dir = r"C:/Users/safwe/Desktop/desktopappchro/transparent_chromosomes"
    karyo_widget = KaryogramWidget(image_dir)
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setWidget(karyo_widget)
    window.setCentralWidget(scroll)
    window.show()
    sys.exit(app.exec_()) 