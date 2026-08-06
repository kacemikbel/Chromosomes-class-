import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem,
    QVBoxLayout, QWidget, QPushButton, QHBoxLayout, QFileDialog, QToolBar, QAction, QColorDialog, QLabel,
    QDialog, QSlider, QSpinBox, QDoubleSpinBox, QSplitter, QFrame, QGridLayout, QMessageBox
)
from PyQt5.QtGui import QPixmap, QIcon, QImage, QPainter, QColor, QPen, QCursor, QTransform
from PyQt5.QtCore import Qt, QRect, pyqtSignal, QLineF, QPointF, QRectF
import numpy as np
import cv2  # Add this import at the top with others

class AdjustmentPanel(QDialog):
    def __init__(self, original_image, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Advanced Image Adjustments")
        self.setMinimumSize(1360, 900)
        # Convert QImage to QPixmap if needed
        if isinstance(original_image, QImage):
            self.original_image = QPixmap.fromImage(original_image)
        else:
            self.original_image = original_image
        self.current_image = self.original_image.copy()
        self._setup_ui()
        self._update_preview()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Create split view for before/after
        splitter = QSplitter(Qt.Horizontal)
        
        # Before view
        before_frame = QFrame()
        before_frame.setFrameStyle(QFrame.StyledPanel)
        before_layout = QVBoxLayout(before_frame)
        before_label = QLabel("Original")
        before_label.setAlignment(Qt.AlignCenter)
        before_layout.addWidget(before_label)
        self.before_view = QLabel()
        self.before_view.setAlignment(Qt.AlignCenter)
        before_layout.addWidget(self.before_view)
        splitter.addWidget(before_frame)
        
        # After view
        after_frame = QFrame()
        after_frame.setFrameStyle(QFrame.StyledPanel)
        after_layout = QVBoxLayout(after_frame)
        after_label = QLabel("Preview")
        after_label.setAlignment(Qt.AlignCenter)
        after_layout.addWidget(after_label)
        self.after_view = QLabel()
        self.after_view.setAlignment(Qt.AlignCenter)
        after_layout.addWidget(self.after_view)
        splitter.addWidget(after_frame)
        
        layout.addWidget(splitter)
        
        # Controls panel
        controls_frame = QFrame()
        controls_frame.setFrameStyle(QFrame.StyledPanel)
        controls_layout = QGridLayout(controls_frame)
        
        # Contrast controls
        contrast_label = QLabel("Contrast:")
        self.contrast_slider = QSlider(Qt.Horizontal)
        self.contrast_slider.setRange(-100, 100)
        self.contrast_slider.setValue(0)
        self.contrast_value = QSpinBox()
        self.contrast_value.setRange(-100, 100)
        self.contrast_value.setValue(0)
        self.contrast_slider.valueChanged.connect(self.contrast_value.setValue)
        self.contrast_value.valueChanged.connect(self.contrast_slider.setValue)
        self.contrast_slider.valueChanged.connect(self._update_preview)
        
        # Brightness controls
        brightness_label = QLabel("Brightness:")
        self.brightness_slider = QSlider(Qt.Horizontal)
        self.brightness_slider.setRange(-100, 100)
        self.brightness_slider.setValue(0)
        self.brightness_value = QSpinBox()
        self.brightness_value.setRange(-100, 100)
        self.brightness_value.setValue(0)
        self.brightness_slider.valueChanged.connect(self.brightness_value.setValue)
        self.brightness_value.valueChanged.connect(self.brightness_slider.setValue)
        self.brightness_slider.valueChanged.connect(self._update_preview)
        
        # Gamma controls
        gamma_label = QLabel("Gamma:")
        self.gamma_slider = QSlider(Qt.Horizontal)
        self.gamma_slider.setRange(1, 300)
        self.gamma_slider.setValue(100)
        self.gamma_value = QDoubleSpinBox()
        self.gamma_value.setRange(0.1, 3.0)
        self.gamma_value.setValue(1.0)
        self.gamma_value.setSingleStep(0.1)
        self.gamma_slider.valueChanged.connect(lambda v: self.gamma_value.setValue(v/100))
        self.gamma_value.valueChanged.connect(lambda v: self.gamma_slider.setValue(int(v*100)))
        self.gamma_slider.valueChanged.connect(self._update_preview)
        
        # Add controls to grid
        controls_layout.addWidget(contrast_label, 0, 0)
        controls_layout.addWidget(self.contrast_slider, 0, 1)
        controls_layout.addWidget(self.contrast_value, 0, 2)
        controls_layout.addWidget(brightness_label, 1, 0)
        controls_layout.addWidget(self.brightness_slider, 1, 1)
        controls_layout.addWidget(self.brightness_value, 1, 2)
        controls_layout.addWidget(gamma_label, 2, 0)
        controls_layout.addWidget(self.gamma_slider, 2, 1)
        controls_layout.addWidget(self.gamma_value, 2, 2)
        
        # Buttons
        button_layout = QHBoxLayout()
        reset_button = QPushButton("Reset")
        reset_button.clicked.connect(self._reset_adjustments)
        apply_button = QPushButton("Apply")
        apply_button.clicked.connect(self.accept)
        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(reset_button)
        button_layout.addWidget(apply_button)
        button_layout.addWidget(cancel_button)
        controls_layout.addLayout(button_layout, 3, 0, 1, 3)
        
        layout.addWidget(controls_frame)
        
        # Style
        self.setStyleSheet("""
            QDialog {
                background-color: #2c3e50;
                color: #ecf0f1;
            }
            QFrame {
                background-color: #34495e;
                border-radius: 8px;
                padding: 10px;
            }
            QLabel {
                color: #ecf0f1;
                font-size: 14px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #999999;
                height: 8px;
                background: #95a5a6;
                margin: 2px 0;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #3498db;
                border: 1px solid #2980b9;
                width: 18px;
                margin: -2px 0;
                border-radius: 9px;
            }
            QSlider::handle:horizontal:hover {
                background: #2980b9;
            }
            QSpinBox, QDoubleSpinBox {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #7f8c8d;
                border-radius: 4px;
                padding: 2px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #2472a4;
            }
        """)

    def _update_preview(self):
        # Convert QPixmap to QImage for processing
        img = self.original_image.toImage()
        width = img.width()
        height = img.height()
        ptr = img.bits()
        ptr.setsize(height * width * 4)
        arr = np.frombuffer(ptr, np.uint8).reshape((height, width, 4))
        
        # Apply adjustments
        contrast = 1.0 + (self.contrast_slider.value() / 100.0)
        brightness = self.brightness_slider.value()
        gamma = self.gamma_value.value()
        
        # Convert to float for processing
        arr = arr.astype(np.float32) / 255.0
        
        # Apply gamma
        arr = np.power(arr, 1.0/gamma)
        
        # Apply contrast and brightness
        arr = (arr - 0.5) * contrast + 0.5
        arr = arr + (brightness / 100.0)
        
        # Clip values
        arr = np.clip(arr, 0, 1)
        
        # Convert back to uint8
        arr = (arr * 255).astype(np.uint8)
        
        # Create QImage from numpy array
        height, width, channel = arr.shape
        bytes_per_line = 4 * width
        adjusted_image = QImage(arr.data, width, height, bytes_per_line, QImage.Format_RGBA8888)
        
        # Update preview
        pixmap = QPixmap.fromImage(adjusted_image)
        self.after_view.setPixmap(pixmap.scaled(self.after_view.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        
        # Store current image
        self.current_image = adjusted_image

    def _reset_adjustments(self):
        self.contrast_slider.setValue(0)
        self.brightness_slider.setValue(0)
        self.gamma_slider.setValue(100)
        self._update_preview()

    def get_adjusted_image(self):
        return self.current_image

class InspectorGraphicsView(QGraphicsView):
    def __init__(self, scene, inspector):
        super().__init__(scene)
        self.inspector = inspector
        self.setRenderHints(
            QPainter.Antialiasing |
            QPainter.SmoothPixmapTransform |
            QPainter.TextAntialiasing
        )
        self.setBackgroundBrush(Qt.white)
        self.setDragMode(QGraphicsView.NoDrag)
        self._zoom = 0

    def wheelEvent(self, event):
        # Zoom in/out with mouse wheel or trackpad
        if event.modifiers() & Qt.ControlModifier or True:  # Always allow zoom
            zoom_in_factor = 1.15
            zoom_out_factor = 1 / zoom_in_factor
            if event.angleDelta().y() > 0:
                zoom_factor = zoom_in_factor
                self._zoom += 1
            else:
                zoom_factor = zoom_out_factor
                self._zoom -= 1
            self.scale(zoom_factor, zoom_factor)
        else:
            super().wheelEvent(event)

    def mousePressEvent(self, event):
        if self.inspector.razor_mode_active and self.inspector.image_item:
            self.inspector.cut_start = self.mapToScene(event.pos())
            if self.inspector.cut_line:
                self.inspector.scene.removeItem(self.inspector.cut_line)
            self.inspector.cut_line = self.inspector.scene.addLine(
                self.inspector.cut_start.x(), self.inspector.cut_start.y(),
                self.inspector.cut_start.x(), self.inspector.cut_start.y(),
                QPen(Qt.red, 2, Qt.DashLine)
            )
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.inspector.razor_mode_active and self.inspector.cut_line and self.inspector.cut_start:
            current_pos = self.mapToScene(event.pos())
            self.inspector.cut_line.setLine(
                self.inspector.cut_start.x(), self.inspector.cut_start.y(),
                current_pos.x(), current_pos.y()
            )
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self.inspector.razor_mode_active and self.inspector.cut_line and self.inspector.cut_start:
            end_pos = self.mapToScene(event.pos())
            img_rect = self.inspector.image_item.sceneBoundingRect()
            line = QLineF(self.inspector.cut_start, end_pos)
            intersections = []
            edges = [
                QLineF(img_rect.topLeft(), img_rect.topRight()),
                QLineF(img_rect.topRight(), img_rect.bottomRight()),
                QLineF(img_rect.bottomRight(), img_rect.bottomLeft()),
                QLineF(img_rect.bottomLeft(), img_rect.topLeft())
            ]
            for edge in edges:
                intersection = QPointF()
                if line.intersect(edge, intersection) == QLineF.BoundedIntersection:
                    intersections.append(intersection)
            if len(intersections) == 2:
                self.inspector._perform_cut(intersections[0], intersections[1])
            self.inspector.scene.removeItem(self.inspector.cut_line)
            self.inspector.cut_line = None
            self.inspector.cut_start = None
        else:
            super().mouseReleaseEvent(event)

class ChromosomeInspector(QMainWindow):
    def __init__(self, image_path=None):
        super().__init__()
        self.setWindowTitle("Chromosome Inspector")
        self.setMinimumSize(1200, 800)
        self.image_path = image_path
        self.move_mode_active = False
        self.razor_mode_active = False
        self.cut_start = None
        self.cut_line = None
        self._setup_ui()
        if image_path:
            self.load_image(image_path)
        # Connect selection change to update active image
        self.scene.selectionChanged.connect(self._on_selection_changed)

    def _on_selection_changed(self):
        selected_items = self.scene.selectedItems()
        if selected_items:
            item = selected_items[0]
            if isinstance(item, QGraphicsPixmapItem):
                self.image_item = item

    def _setup_ui(self):
        # Central widget and layout
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Tool bar for actions
        self.toolbar = QToolBar("Tools", self)
        self.addToolBar(Qt.LeftToolBarArea, self.toolbar)
        self.toolbar.setMovable(False)

        # Add Cursor tool action (arrow icon)
        self.action_cursor = QAction(QIcon(), "Cursor", self)
        self.action_cursor.setIcon(QIcon.fromTheme("arrow", QIcon()))
        self.toolbar.addAction(self.action_cursor)

        # Add tool actions (icons can be replaced with better ones)
        self.action_contrast = QAction(QIcon(), "Adjust Contrast", self)
        self.action_razor = QAction(QIcon(), "Razor (Cut)", self)
        self.action_move = QAction(QIcon(), "Move/Transform", self)
        self.action_blend = QAction(QIcon(), "Blend Parts", self)
        self.action_save = QAction(QIcon(), "Save Changes", self)
        self.toolbar.addAction(self.action_cursor)
        self.toolbar.addAction(self.action_contrast)
        self.toolbar.addAction(self.action_razor)
        self.toolbar.addAction(self.action_move)
        self.toolbar.addAction(self.action_blend)
        self.toolbar.addSeparator()
        self.toolbar.addAction(self.action_save)

        # Graphics view and scene
        self.scene = QGraphicsScene(self)
        self.view = InspectorGraphicsView(self.scene, self)
        layout.addWidget(self.view)

        # Placeholder for loaded image item
        self.image_item = None
        self.guide_label = QLabel("")
        self.guide_label.setStyleSheet("font-size: 15px; color: #2980b9; background: #f8faff; border: 1px solid #b2bec3; border-radius: 8px; padding: 8px 16px;")
        self.guide_label.setAlignment(Qt.AlignCenter)
        self.guide_label.hide()
        self.centralWidget().layout().addWidget(self.guide_label)

        # Connect tool actions to placeholder methods
        self.action_cursor.triggered.connect(self.cursor_tool)
        self.action_contrast.triggered.connect(self.adjust_contrast)
        self.action_razor.triggered.connect(self.razor_tool)
        self.action_move.triggered.connect(self.move_tool)
        self.action_blend.triggered.connect(self.blend_tool)
        self.action_save.triggered.connect(self.save_changes)

    def load_image(self, image_path):
        pixmap = QPixmap(image_path)
        if self.image_item:
            self.scene.removeItem(self.image_item)
        self.image_item = QGraphicsPixmapItem(pixmap)
        self.image_item.setFlag(QGraphicsPixmapItem.ItemIsMovable, True)
        self.image_item.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
        self.image_item.setFlag(QGraphicsPixmapItem.ItemIsFocusable, True)
        self.image_item.setTransformationMode(Qt.SmoothTransformation)
        self.image_item.setCursor(Qt.OpenHandCursor)
        self.image_item.setZValue(1)
        self.image_item.setScale(1.0)
        self.image_item.setRotation(0)
        center = pixmap.rect().center()
        self.image_item.setTransformOriginPoint(center)
        self.scene.addItem(self.image_item)
        self.view.setSceneRect(self.scene.itemsBoundingRect())

    def move_tool(self):
        self.move_mode_active = True
        self.guide_label.setText(
            "<b>Move/Transform Mode:</b> Drag to move | Q/E or double-click: rotate | Ctrl+wheel or +/-: scale | Click another tool to exit."
        )
        self.guide_label.show()
        # Set focus to the image item for key events
        if self.image_item:
            self.image_item.setSelected(True)
            self.image_item.setFocus()

    def adjust_contrast(self):
        self.move_mode_active = False
        self.razor_mode_active = False
        self.guide_label.hide()
        
        if not self.image_item:
            return
            
        # Get the current image
        pixmap = self.image_item.pixmap()
        
        # Show adjustment panel
        panel = AdjustmentPanel(pixmap, self)
        if panel.exec_() == QDialog.Accepted:
            # Apply the adjusted image
            adjusted_image = panel.get_adjusted_image()
            adjusted_pixmap = QPixmap.fromImage(adjusted_image)
            self.image_item.setPixmap(adjusted_pixmap)
            self.view.setSceneRect(self.scene.itemsBoundingRect())

    def razor_tool(self):
        self.move_mode_active = False
        self.razor_mode_active = True
        self.guide_label.setText(
            "<b>Razor Tool:</b> Click and drag to draw a cut line. Release to make the cut."
        )
        self.guide_label.show()
        # Change cursor to crosshair
        self.view.setCursor(Qt.CrossCursor)
        # Clear any existing cut line
        if self.cut_line:
            self.scene.removeItem(self.cut_line)
            self.cut_line = None

    def blend_tool(self):
        self.move_mode_active = False
        self.guide_label.hide()
        selected_items = [item for item in self.scene.selectedItems() if isinstance(item, QGraphicsPixmapItem)]
        if len(selected_items) != 2:
            QMessageBox.warning(self, "Blend Parts", "Please select exactly two parts to blend (hold Ctrl and click both).")
            return
        item1, item2 = selected_items
        from PyQt5.QtWidgets import QGraphicsScene
        # Create a temporary scene
        temp_scene = QGraphicsScene()
        # Clone items with all transforms
        def clone_item(item):
            clone = QGraphicsPixmapItem(item.pixmap())
            clone.setPos(item.pos())
            clone.setRotation(item.rotation())
            clone.setScale(item.scale())
            clone.setTransformOriginPoint(item.transformOriginPoint())
            return clone
        c1 = clone_item(item1)
        c2 = clone_item(item2)
        temp_scene.addItem(c1)
        temp_scene.addItem(c2)
        # Compute bounding rect of both items in scene coordinates
        bounding_rect = c1.sceneBoundingRect().united(c2.sceneBoundingRect())
        # Render to a large QImage
        temp_size = 256
        img = QImage(temp_size, temp_size, QImage.Format_RGBA8888)
        img.fill(Qt.transparent)
        painter = QPainter(img)
        # Center the bounding rect in the temp image
        target_rect = QRectF(0, 0, temp_size, temp_size)
        source_rect = bounding_rect
        # Center source_rect in target_rect
        dx = (temp_size - source_rect.width()) / 2 - source_rect.left()
        dy = (temp_size - source_rect.height()) / 2 - source_rect.top()
        painter.translate(dx, dy)
        temp_scene.render(painter, target=target_rect, source=source_rect)
        painter.end()
        # Find bounding box of non-transparent pixels
        arr = np.array(img)
        if arr.ndim == 3 and arr.shape[2] == 4:
            alpha = arr[..., 3]
            coords = cv2.findNonZero((alpha > 0).astype(np.uint8))
            if coords is not None:
                x, y, w_box, h_box = cv2.boundingRect(coords)
                cropped = img.copy(x, y, w_box, h_box)
            else:
                cropped = QImage(1, 1, QImage.Format_RGBA8888)
                cropped.fill(Qt.transparent)
        else:
            cropped = QImage(1, 1, QImage.Format_RGBA8888)
            cropped.fill(Qt.transparent)
        # Center the cropped region in a 128x128 transparent image
        size = 128
        merged_img = QImage(size, size, QImage.Format_RGBA8888)
        merged_img.fill(Qt.transparent)
        painter = QPainter(merged_img)
        dx = (size - cropped.width()) // 2
        dy = (size - cropped.height()) // 2
        painter.drawImage(dx, dy, cropped)
        painter.end()
        self.scene.removeItem(item1)
        self.scene.removeItem(item2)
        merged_item = QGraphicsPixmapItem(QPixmap.fromImage(merged_img))
        merged_item.setPos(item1.pos())
        merged_item.setTransformOriginPoint(QPointF(size/2, size/2))
        merged_item.setFlag(QGraphicsPixmapItem.ItemIsMovable, True)
        merged_item.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
        merged_item.setFlag(QGraphicsPixmapItem.ItemIsFocusable, True)
        self.scene.addItem(merged_item)
        merged_item.setSelected(True)
        self.image_item = merged_item
        self.view.setSceneRect(self.scene.itemsBoundingRect())

    def cursor_tool(self):
        self.move_mode_active = False
        self.razor_mode_active = False
        self.view.setCursor(Qt.ArrowCursor)
        self.guide_label.hide()

    def keyPressEvent(self, event):
        if self.move_mode_active and self.image_item:
            if event.key() == Qt.Key_Q:
                self.image_item.setRotation(self.image_item.rotation() - 5)
            elif event.key() == Qt.Key_E:
                self.image_item.setRotation(self.image_item.rotation() + 5)
            elif event.key() == Qt.Key_M:
                s = self.image_item.scale()
                self.image_item.setScale(-s if s > 0 else abs(s))
            elif event.key() in (Qt.Key_Plus, Qt.Key_Equal):
                self.image_item.setScale(self.image_item.scale() * 1.1)
            elif event.key() == Qt.Key_Minus:
                self.image_item.setScale(self.image_item.scale() * 0.9)
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)

    def wheelEvent(self, event):
        if self.move_mode_active and self.image_item:
            if event.modifiers() & Qt.ControlModifier:
                factor = 1.1 if event.angleDelta().y() > 0 else 0.9
                self.image_item.setScale(self.image_item.scale() * factor)
            else:
                super().wheelEvent(event)
        else:
            super().wheelEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.move_mode_active and self.image_item:
            self.image_item.setRotation(self.image_item.rotation() + 90)
        else:
            super().mouseDoubleClickEvent(event)

    def _perform_cut(self, start_point, end_point):
        # Get the current image
        pixmap = self.image_item.pixmap()
        image = pixmap.toImage()
        width = image.width()
        height = image.height()
        ptr = image.bits()
        ptr.setsize(height * width * 4)
        arr = np.frombuffer(ptr, np.uint8).reshape((height, width, 4)).copy()

        # Map scene points to image coordinates
        item_transform = self.image_item.sceneTransform()
        invert_transform, inverted = item_transform.inverted()
        if not inverted:
            return  # Can't invert transform, abort
        img_start = invert_transform.map(start_point)
        img_end = invert_transform.map(end_point)
        def clamp_point(pt):
            return int(np.clip(pt.x(), 0, width - 1)), int(np.clip(pt.y(), 0, height - 1))
        start_x, start_y = clamp_point(img_start)
        end_x, end_y = clamp_point(img_end)

        # Create a blank mask for the alpha channel
        alpha = arr[:, :, 3]
        fg_mask = (alpha > 0).astype(np.uint8) * 255
        cv2.line(fg_mask, (start_x, start_y), (end_x, end_y), 0, thickness=2)
        contours, hierarchy = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if len(contours) < 2:
            return

        # Save original transform
        orig_pos = self.image_item.pos()
        orig_rot = self.image_item.rotation()
        orig_scale = self.image_item.scale()
        orig_origin = self.image_item.transformOriginPoint()

        self.scene.removeItem(self.image_item)

        for contour in contours:
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.drawContours(mask, [contour], -1, 255, thickness=cv2.FILLED)
            arr_part = arr.copy()
            arr_part[mask == 0] = [0, 0, 0, 0]
            part_item = QGraphicsPixmapItem(QPixmap.fromImage(QImage(arr_part.data, width, height, 4 * width, QImage.Format_RGBA8888)))
            part_item.setPos(orig_pos)
            part_item.setRotation(orig_rot)
            part_item.setScale(orig_scale)
            # Set transform origin to center
            center = part_item.pixmap().rect().center()
            part_item.setTransformOriginPoint(center)
            part_item.setFlag(QGraphicsPixmapItem.ItemIsMovable, True)
            part_item.setFlag(QGraphicsPixmapItem.ItemIsSelectable, True)
            part_item.setFlag(QGraphicsPixmapItem.ItemIsFocusable, True)
            self.scene.addItem(part_item)

        self.view.setSceneRect(self.scene.itemsBoundingRect())

    def save_changes(self):
        if not self.image_item or not self.image_path:
            return
            
        # Get the current image state
        pixmap = self.image_item.pixmap()
        
        # Save to the original file
        pixmap.save(self.image_path)
        
        # Show success message
        QMessageBox.information(self, "Success", "Changes saved successfully!")
        
        # Close the inspector
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # For demo/testing, open a file dialog to pick an image
    file_dialog = QFileDialog()
    file_dialog.setNameFilter("Images (*.png *.jpg *.jpeg)")
    if file_dialog.exec_():
        image_path = file_dialog.selectedFiles()[0]
    else:
        image_path = None
    window = ChromosomeInspector(image_path)
    window.show()
    sys.exit(app.exec_()) 