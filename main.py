import sys
import os
import cv2
import numpy as np
from datetime import datetime
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                               QScrollArea, QGridLayout, QMessageBox, QSlider,
                               QSpinBox, QGroupBox, QCheckBox)
from PySide6.QtCore import QTimer, Qt, QThread, Signal, QRect, QPoint
from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QImage, QFont
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from skimage import filters, morphology, measure, segmentation
from skimage.feature import peak_local_max
from skimage.filters import threshold_otsu, threshold_local
from skimage.morphology import disk
from skimage.segmentation import watershed
from skimage.measure import label, regionprops
import json

class CameraThread(QThread):
    frame_ready = Signal(np.ndarray)
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.camera = None
        
    def run(self):
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            self.camera = cv2.VideoCapture(1)  # Try alternative camera
        if not self.camera.isOpened():
            return
            
        self.running = True
        while self.running:
            ret, frame = self.camera.read()
            if ret:
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.frame_ready.emit(frame_rgb)
            self.msleep(30)  # ~30 FPS
            
    def stop(self):
        self.running = False
        if self.camera:
            self.camera.release()
        self.wait()

class AnnotationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.annotations = []
        self.current_annotation = None
        self.drawing = False
        self.start_point = None
        self.setMouseTracking(True)
        
    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw existing annotations
        for annotation in self.annotations:
            painter.setPen(QPen(QColor(255, 0, 0), 2))
            painter.drawRect(annotation)
            
        # Draw current annotation being drawn
        if self.current_annotation:
            painter.setPen(QPen(QColor(255, 0, 0), 2))
            painter.drawRect(self.current_annotation)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drawing = True
            self.start_point = event.pos()
            self.current_annotation = QRect(self.start_point, self.start_point)
            self.update()
    
    def mouseMoveEvent(self, event):
        if self.drawing and self.start_point:
            self.current_annotation = QRect(self.start_point, event.pos()).normalized()
            self.update()
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.drawing:
            self.drawing = False
            if self.current_annotation and self.current_annotation.width() > 5 and self.current_annotation.height() > 5:
                self.annotations.append(self.current_annotation)
            self.current_annotation = None
            self.update()
    
    def clear_annotations(self):
        self.annotations.clear()
        self.current_annotation = None
        self.update()

class AnalysisWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_image = None
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Analysis controls
        controls_group = QGroupBox("Analysis Controls")
        controls_layout = QHBoxLayout()
        
        self.segmentation_btn = QPushButton("Run Segmentation")
        self.segmentation_btn.clicked.connect(lambda: self.run_segmentation(self.current_image))
        
        self.counting_btn = QPushButton("Count Intense Points")
        self.counting_btn.clicked.connect(lambda: self.count_intense_points(self.current_image))
        
        self.clear_btn = QPushButton("Clear Results")
        self.clear_btn.clicked.connect(self.clear_results)
        
        controls_layout.addWidget(self.segmentation_btn)
        controls_layout.addWidget(self.counting_btn)
        controls_layout.addWidget(self.clear_btn)
        controls_group.setLayout(controls_layout)
        
        # Results display
        self.results_label = QLabel("Analysis results will appear here")
        self.results_label.setAlignment(Qt.AlignCenter)
        self.results_label.setMinimumHeight(100)
        
        # Matplotlib figure for displaying results
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)
        
        layout.addWidget(controls_group)
        layout.addWidget(self.results_label)
        layout.addWidget(self.canvas)
        
        self.setLayout(layout)
        
    def set_current_image(self, image):
        self.current_image = image
        if image is not None:
            self.results_label.setText("Image loaded. Ready for analysis.")
        else:
            self.results_label.setText("No image available for analysis")
        
    def run_segmentation(self, image=None, annotations=None):
        if image is None:
            self.results_label.setText("No image available for analysis")
            return
            
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
                
            # Apply threshold
            thresh = threshold_otsu(gray)
            binary = gray > thresh
            
            # Morphological operations
            kernel = disk(2)
            binary = morphology.opening(binary, kernel)
            binary = morphology.closing(binary, kernel)
            
            # Distance transform and watershed
            distance = morphology.distance_transform_edt(binary)
            peaks = peak_local_max(distance, min_distance=10)
            
            # Create markers
            markers = np.zeros_like(gray, dtype=np.int32)
            markers[peaks[:, 0], peaks[:, 1]] = 1
            markers = label(markers)
            
            # Watershed segmentation
            labels = watershed(-distance, markers, mask=binary)
            
            # Count regions
            regions = regionprops(labels)
            count = len(regions)
            
            # Display results
            self.figure.clear()
            ax1 = self.figure.add_subplot(121)
            ax1.imshow(image)
            ax1.set_title('Original Image')
            ax1.axis('off')
            
            ax2 = self.figure.add_subplot(122)
            ax2.imshow(labels, cmap='tab20')
            ax2.set_title(f'Segmentation Result\n{count} regions detected')
            ax2.axis('off')
            
            self.canvas.draw()
            self.results_label.setText(f"Segmentation complete! {count} regions detected.")
            
        except Exception as e:
            self.results_label.setText(f"Error during segmentation: {str(e)}")
    
    def count_intense_points(self, image=None, annotations=None):
        if image is None:
            self.results_label.setText("No image available for analysis")
            return
            
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            else:
                gray = image
                
            # Apply adaptive threshold for intense points
            thresh = threshold_local(gray, block_size=15, offset=10)
            binary = gray > thresh
            
            # Find connected components
            labels = label(binary)
            regions = regionprops(labels)
            
            # Filter by area and intensity
            intense_points = []
            for region in regions:
                if region.area > 5 and region.area < 100:  # Adjust thresholds as needed
                    intense_points.append(region)
            
            count = len(intense_points)
            
            # Display results
            self.figure.clear()
            ax1 = self.figure.add_subplot(121)
            ax1.imshow(image)
            ax1.set_title('Original Image')
            ax1.axis('off')
            
            ax2 = self.figure.add_subplot(122)
            ax2.imshow(binary, cmap='gray')
            ax2.set_title(f'Intense Points Detection\n{count} points found')
            ax2.axis('off')
            
            self.canvas.draw()
            self.results_label.setText(f"Intense points counting complete! {count} points detected.")
            
        except Exception as e:
            self.results_label.setText(f"Error during counting: {str(e)}")
    
    def clear_results(self):
        self.figure.clear()
        self.canvas.draw()
        self.results_label.setText("Analysis results cleared")

class GalleryWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.images = []
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Gallery controls
        controls_layout = QHBoxLayout()
        self.refresh_btn = QPushButton("Refresh Gallery")
        self.refresh_btn.clicked.connect(self.load_images)
        controls_layout.addWidget(self.refresh_btn)
        controls_layout.addStretch()
        layout.addLayout(controls_layout)
        
        # Scroll area for images
        self.scroll_area = QScrollArea()
        self.scroll_widget = QWidget()
        self.grid_layout = QGridLayout(self.scroll_widget)
        self.scroll_area.setWidget(self.scroll_widget)
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)
        
        self.setLayout(layout)
        
    def load_images(self):
        # Clear existing images
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)
        
        # Load images from saved folder
        saved_folder = "saved_images"
        if not os.path.exists(saved_folder):
            return
            
        row, col = 0, 0
        max_cols = 4
        
        for filename in sorted(os.listdir(saved_folder)):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filepath = os.path.join(saved_folder, filename)
                
                # Create image widget
                image_label = QLabel()
                pixmap = QPixmap(filepath)
                scaled_pixmap = pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                image_label.setPixmap(scaled_pixmap)
                image_label.setAlignment(Qt.AlignCenter)
                image_label.setStyleSheet("border: 1px solid gray; padding: 5px;")
                
                # Add filename label
                name_label = QLabel(filename)
                name_label.setAlignment(Qt.AlignCenter)
                name_label.setWordWrap(True)
                
                # Create container widget
                container = QWidget()
                container_layout = QVBoxLayout(container)
                container_layout.addWidget(image_label)
                container_layout.addWidget(name_label)
                
                self.grid_layout.addWidget(container, row, col)
                
                col += 1
                if col >= max_cols:
                    col = 0
                    row += 1

class CameraApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.camera_thread = None
        self.current_frame = None
        self.saved_folder = "saved_images"
        
        # Create saved images folder
        if not os.path.exists(self.saved_folder):
            os.makedirs(self.saved_folder)
            
        self.setup_ui()
        self.setup_camera()
        
    def setup_ui(self):
        self.setWindowTitle("PATHCAM - Camera Application")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout()
        
        # Left panel - Camera and controls
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        
        # Camera display
        self.camera_label = QLabel()
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setStyleSheet("border: 2px solid gray;")
        left_layout.addWidget(self.camera_label)
        
        # Camera controls
        camera_controls = QHBoxLayout()
        self.capture_btn = QPushButton("Capture Image")
        self.capture_btn.clicked.connect(self.capture_image)
        self.capture_btn.setEnabled(False)
        
        self.start_stop_btn = QPushButton("Start Camera")
        self.start_stop_btn.clicked.connect(self.toggle_camera)
        
        camera_controls.addWidget(self.start_stop_btn)
        camera_controls.addWidget(self.capture_btn)
        left_layout.addLayout(camera_controls)
        
        # Annotation widget
        self.annotation_widget = AnnotationWidget()
        self.annotation_widget.setMinimumHeight(200)
        left_layout.addWidget(QLabel("Draw annotations (click and drag):"))
        left_layout.addWidget(self.annotation_widget)
        
        left_panel.setLayout(left_layout)
        
        # Right panel - Analysis and Gallery
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        
        # Analysis widget
        self.analysis_widget = AnalysisWidget()
        right_layout.addWidget(self.analysis_widget)
        
        # Gallery widget
        self.gallery_widget = GalleryWidget()
        right_layout.addWidget(self.gallery_widget)
        
        right_panel.setLayout(right_layout)
        
        # Add panels to main layout
        main_layout.addWidget(left_panel, 2)
        main_layout.addWidget(right_panel, 1)
        
        central_widget.setLayout(main_layout)
        
    def setup_camera(self):
        self.camera_thread = CameraThread()
        self.camera_thread.frame_ready.connect(self.update_frame)
        self.camera_thread.start()
        
    def update_frame(self, frame):
        self.current_frame = frame
        height, width, channel = frame.shape
        bytes_per_line = 3 * width
        q_image = QImage(frame.data, width, height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_image)
        scaled_pixmap = pixmap.scaled(self.camera_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.camera_label.setPixmap(scaled_pixmap)
        self.capture_btn.setEnabled(True)
        
        # Update analysis widget with current frame
        self.analysis_widget.set_current_image(frame)
        
    def toggle_camera(self):
        if self.camera_thread and self.camera_thread.running:
            self.camera_thread.stop()
            self.start_stop_btn.setText("Start Camera")
            self.capture_btn.setEnabled(False)
        else:
            self.setup_camera()
            self.start_stop_btn.setText("Stop Camera")
            
    def capture_image(self):
        if self.current_frame is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.png"
            filepath = os.path.join(self.saved_folder, filename)
            
            # Save the image
            cv2.imwrite(filepath, cv2.cvtColor(self.current_frame, cv2.COLOR_RGB2BGR))
            
            # Save annotations if any
            if self.annotation_widget.annotations:
                annotation_data = []
                for annotation in self.annotation_widget.annotations:
                    annotation_data.append({
                        'x': annotation.x(),
                        'y': annotation.y(),
                        'width': annotation.width(),
                        'height': annotation.height()
                    })
                
                annotation_file = filepath.replace('.png', '_annotations.json')
                with open(annotation_file, 'w') as f:
                    json.dump(annotation_data, f)
            
            QMessageBox.information(self, "Image Saved", f"Image saved as {filename}")
            self.gallery_widget.load_images()
            
    def closeEvent(self, event):
        if self.camera_thread:
            self.camera_thread.stop()
        event.accept()

def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    window = CameraApp()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main() 