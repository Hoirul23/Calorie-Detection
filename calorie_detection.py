import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, 
                             QWidget, QTextEdit, QMessageBox, QFrame)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QImage, QPixmap, QFont
import os

os.environ['QT_QPA_PLATFORM'] = 'xcb'
os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH', None)

KALORI_PER_PORSI = {
    "Ayam Goreng": 260,  
    "Ayam Pop": 132.5,    
    "Bakso": 202,  
    "Bubur Ayam": 155, 
    "Ikan": 167,  
    "Kentang Goreng": 140, 
    "Nasi Goreng": 267,  
    "Nasi Putih": 175,  
    "Rendang": 193,  
    "Salad Sayuran": 14,  
    "Sate": 466,  
    "Steik Daging": 195, 
    "Telur": 155,  
}

class FoodDetectionApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.model = None
        self.cap = None
        self.camera_active = False
        self.init_ui()
        self.load_model()
        
    def init_ui(self):
        self.setWindowTitle('Food Calorie Detection')
        self.setGeometry(100, 100, 1400, 900)
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFF0DC;
            }
            QLabel {
                color: #543A14;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QPushButton {
                color: #543A14;
                border: none;
                padding: 16px 32px;
                border-radius: 12px;
                font-weight: 600;
                font-size: 16px;
                min-width: 200px;
                font-family: 'Segoe UI', Arial, sans-serif;
                letter-spacing: 0.5px;
                transition: all 0.3s ease;
            }
            QPushButton:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px rgba(84, 58, 20, 0.2);
            }
            QPushButton:pressed {
                transform: translateY(0px);
                box-shadow: 0 2px 10px rgba(84, 58, 20, 0.1);
            }
            QPushButton#cameraButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #F0BB78, stop:1 #E0AB68);
                border: 2px solid #543A14;
            }
            QPushButton#cameraButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #E0AB68, stop:1 #D09B58);
                border-color: #131010;
            }
            QPushButton#cameraButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #D09B58, stop:1 #C08B48);
                border: 2px solid #131010;
            }
            QPushButton#cameraButton:checked:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #C08B48, stop:1 #B07B38);
                border-color: #131010;
            }
            QTextEdit {
                background-color: #FFFFFF;
                color: #543A14;
                border: 2px solid #F0BB78;
                border-radius: 10px;
                padding: 15px;
                font-size: 14px;
                font-family: 'Segoe UI', Arial, sans-serif;
                selection-background-color: #F0BB78;
            }
            QFrame#videoFrame {
                border: 3px solid #F0BB78;
                border-radius: 15px;
                background-color: #FFFFFF;
                padding: 3px;
                box-shadow: 0 4px 15px rgba(84, 58, 20, 0.1);
            }
            QFrame#infoFrame {
                border: 3px solid #F0BB78;
                border-radius: 15px;
                background-color: #FFFFFF;
                padding: 25px;
                box-shadow: 0 4px 15px rgba(84, 58, 20, 0.1);
            }
            QFrame#separator {
                background-color: #F0BB78;
                border: none;
                height: 2px;
                margin: 20px 0px;
                border-radius: 1px;
            }
            QFrame#buttonFrame {
                background-color: #FFFFFF;
                border: 3px solid #F0BB78;
                border-radius: 15px;
                padding: 25px;
                margin-top: 10px;
                box-shadow: 0 4px 15px rgba(84, 58, 20, 0.1);
            }
        """)
        
        central_widget = QWidget()
        central_widget.setStyleSheet("background-color: #FFF0DC;")
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout()
        main_layout.setSpacing(30)
        main_layout.setContentsMargins(30, 30, 30, 30)
        central_widget.setLayout(main_layout)
        
        left_layout = QVBoxLayout()
        left_layout.setSpacing(25)
        
        video_frame = QFrame()
        video_frame.setObjectName("videoFrame")
        video_frame.setMinimumSize(800, 600)
        video_layout = QVBoxLayout()
        video_layout.setContentsMargins(15, 15, 15, 15)
        video_frame.setLayout(video_layout)
        
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("""
            QLabel {
                background-color: #131010;
                border-radius: 10px;
                min-height: 480px;
                font-size: 16px;
                color: #F0BB78;
            }
        """)
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setText("Camera feed will appear here")
        video_layout.addWidget(self.video_label)
        
        left_layout.addWidget(video_frame)
        
        button_frame = QFrame()
        button_frame.setObjectName("buttonFrame")
        button_layout = QVBoxLayout()
        button_layout.setSpacing(20)
        button_layout.setContentsMargins(30, 30, 30, 30)
        button_frame.setLayout(button_layout)
        
        control_title = QLabel('Camera Control')
        control_title.setAlignment(Qt.AlignCenter)
        control_title.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 22px;
                font-weight: 700;
                padding: 5px 0px 20px 0px;
                letter-spacing: 1px;
            }
        """)
        button_layout.addWidget(control_title)
        
        self.camera_btn = QPushButton('Start Camera')
        self.camera_btn.setObjectName("cameraButton")
        self.camera_btn.setCheckable(True)
        self.camera_btn.setChecked(False)
        self.camera_btn.clicked.connect(self.toggle_camera)
        
        button_layout.addWidget(self.camera_btn)
        
        self.camera_status = QLabel('Camera: Ready')
        self.camera_status.setAlignment(Qt.AlignCenter)
        self.camera_status.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 14px;
                font-weight: 500;
                padding: 12px;
                background-color: #FFF0DC;
                border-radius: 8px;
                margin-top: 15px;
                border: 1px solid #F0BB78;
            }
        """)
        button_layout.addWidget(self.camera_status)
        
        left_layout.addWidget(button_frame)
        
        right_layout = QVBoxLayout()
        right_layout.setSpacing(25)
        
        info_frame = QFrame()
        info_frame.setObjectName("infoFrame")
        info_frame.setMaximumWidth(450)
        info_layout = QVBoxLayout()
        info_layout.setSpacing(20)
        info_frame.setLayout(info_layout)
        
        title = QLabel('Food Calorie Detection')
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 26px;
                font-weight: 700;
                padding: 10px 0px;
                letter-spacing: 1px;
            }
        """)
        info_layout.addWidget(title)
        
        self.status_label = QLabel('System Ready')
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 14px;
                font-weight: 500;
                padding: 10px;
                background-color: #FFF0DC;
                border-radius: 8px;
                border: 1px solid #F0BB78;
            }
        """)
        info_layout.addWidget(self.status_label)
        
        separator = QFrame()
        separator.setObjectName("separator")
        info_layout.addWidget(separator)
        
        results_title = QLabel('Detection Results')
        results_title.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 20px;
                font-weight: 600;
                padding: 5px 0px 10px 0px;
            }
        """)
        info_layout.addWidget(results_title)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(300)
        info_layout.addWidget(self.results_text)
        
        calories_frame = QFrame()
        calories_frame.setStyleSheet("""
            QFrame {
                background-color: #F0BB78;
                border-radius: 12px;
                padding: 5px;
            }
        """)
        calories_layout = QVBoxLayout()
        calories_frame.setLayout(calories_layout)
        
        self.calories_label = QLabel('0')
        self.calories_label.setAlignment(Qt.AlignCenter)
        self.calories_label.setStyleSheet("""
            QLabel {
                background-color: #543A14;
                color: #FFF0DC;
                font-size: 36px;
                font-weight: 700;
                padding: 25px;
                border-radius: 10px;
                margin: 5px;
            }
        """)
        calories_layout.addWidget(self.calories_label)
        
        calories_subtitle = QLabel('Total Calories (kcal)')
        calories_subtitle.setAlignment(Qt.AlignCenter)
        calories_subtitle.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 16px;
                font-weight: 600;
                margin: 10px 0px 5px 0px;
            }
        """)
        calories_layout.addWidget(calories_subtitle)
        
        info_layout.addWidget(calories_frame)
        
        instructions = QLabel(
            'For best results:\n'
            '• Ensure good lighting\n'
            '• Place food items clearly in frame\n'
            '• Avoid overlapping items\n'
            '• Use plain background when possible'
        )
        instructions.setStyleSheet("""
            QLabel {
                color: #543A14;
                font-size: 13px;
                padding: 20px;
                background-color: #FFF0DC;
                border-radius: 10px;
                border: 1px solid #F0BB78;
                line-height: 1.6;
            }
        """)
        instructions.setWordWrap(True)
        info_layout.addWidget(instructions)
        
        info_layout.addStretch()
        right_layout.addWidget(info_frame)
        
        main_layout.addLayout(left_layout)
        main_layout.addLayout(right_layout)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        
    def load_model(self):
        try:
            from ultralytics import YOLO
            
            self.model = YOLO('food4.pt')
            print("Model loaded successfully using Ultralytics!")
            print(f"Model classes: {self.model.names}")
            self.status_label.setText('Model Loaded - Ready for Detection')
            
        except Exception as e:
            print(f"Error loading model: {e}")
            self.status_label.setText('Model Loading Failed')
            QMessageBox.warning(self, "Model Error", 
                               f"Failed to load model: {str(e)}")
            self.model = None
    
    def is_model_loaded(self):
        return self.model is not None
        
    def toggle_camera(self):
        if self.camera_btn.isChecked():
            if not self.is_model_loaded():
                QMessageBox.warning(self, "Model Error", 
                                   "Model not loaded properly. Cannot start camera.")
                self.camera_btn.setChecked(False)
                return
                
            if self.cap is None:
                for camera_index in [2, 0, 1]:
                    self.cap = cv2.VideoCapture(camera_index)
                    if self.cap.isOpened():
                        print(f"Camera found at index {camera_index}")
                        self.status_label.setText(f'Camera {camera_index} Active - Detecting')
                        self.camera_status.setText(f'Camera: Active (Index {camera_index})')
                        self.camera_status.setStyleSheet("""
                            QLabel {
                                color: #543A14;
                                font-size: 14px;
                                font-weight: 500;
                                padding: 12px;
                                background-color: #FFF0DC;
                                border-radius: 8px;
                                margin-top: 15px;
                                border: 2px solid #543A14;
                            }
                        """)
                        break
                    else:
                        self.cap = None
                
                if self.cap is None:
                    QMessageBox.warning(self, "Camera Error", 
                                       "Cannot access camera.")
                    self.camera_btn.setChecked(False)
                    return
                    
            self.timer.start(20)
            self.camera_btn.setText('Stop Camera')
            self.camera_active = True
            
        else:
            if self.timer.isActive():
                self.timer.stop()
            if self.cap:
                self.cap.release()
                self.cap = None
            self.video_label.clear()
            self.video_label.setText("Camera feed will appear here")
            self.status_label.setText('System Stopped')
            self.camera_status.setText('Camera: Ready')
            self.camera_status.setStyleSheet("""
                QLabel {
                    color: #543A14;
                    font-size: 14px;
                    font-weight: 500;
                    padding: 12px;
                    background-color: #FFF0DC;
                    border-radius: 8px;
                    margin-top: 15px;
                    border: 1px solid #F0BB78;
                }
            """)
            self.camera_btn.setText('Start Camera')
            self.results_text.clear()
            self.calories_label.setText('0')
            self.calories_label.setStyleSheet("""
                QLabel {
                    background-color: #543A14;
                    color: #FFF0DC;
                    font-size: 36px;
                    font-weight: 700;
                    padding: 25px;
                    border-radius: 10px;
                    margin: 5px;
                }
            """)
            self.camera_active = False
        
    def update_frame(self):
        if self.cap and self.cap.isOpened() and self.is_model_loaded():
            ret, frame = self.cap.read()
            if ret:
                try:
                    results = self.model(frame, conf=0.3)
                    
                    current_detections = {}
                    total_calories = 0
                    
                    if len(results) > 0:
                        annotated_frame = results[0].plot()
                        
                        current_detections, total_calories = self.update_detections(results[0])
                        
                        rgb_image = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                    else:
                        rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    
                    h, w, ch = rgb_image.shape
                    bytes_per_line = ch * w
                    qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
                    pixmap = QPixmap.fromImage(qt_image)
                    self.video_label.setPixmap(pixmap.scaled(
                        self.video_label.width(), 
                        self.video_label.height(),
                        Qt.KeepAspectRatio
                    ))
                    
                    detected_count = sum(current_detections.values())
                    if detected_count > 0:
                        self.status_label.setText(f'Detecting {detected_count} item(s)')
                    else:
                        self.status_label.setText('Camera Active - No food detected')
                    
                except Exception as e:
                    print(f"Error dalam deteksi: {e}")
                    self.status_label.setText('Detection Error')
            
    def update_detections(self, result):
        current_detections = {}
        total_calories = 0
        
        if result.boxes is not None and len(result.boxes) > 0:
            boxes = result.boxes
            class_ids = boxes.cls.cpu().numpy().astype(int)
            confidences = boxes.conf.cpu().numpy()
            
            class_names = result.names
            
            for class_id, confidence in zip(class_ids, confidences):
                food_name = class_names[class_id]
                
                if food_name in KALORI_PER_PORSI and confidence > 0.3:
                    if food_name in current_detections:
                        current_detections[food_name] += 1
                    else:
                        current_detections[food_name] = 1
            
            for food_name, count in current_detections.items():
                if food_name in KALORI_PER_PORSI:
                    total_calories += KALORI_PER_PORSI[food_name] * count
            
            self.update_results(current_detections, total_calories)
        
        else:
            self.update_results({}, 0)
            
        return current_detections, total_calories
            
    def update_results(self, detections, total_calories):
        if not detections:
            self.results_text.setHtml("""
                <div style='text-align: center; color: #543A14; padding: 30px;'>
                    <h3 style='color: #543A14; margin-bottom: 15px; font-size: 18px;'>No Food Detected</h3>
                    <p style='color: #543A14;'>Point camera at food items for analysis</p>
                </div>
            """)
            self.calories_label.setText('0')
            return
            
        html_text = """
        <div style='color: #543A14;'>
            <h3 style='margin-bottom: 20px; color: #543A14; font-size: 18px;'>Detected Items</h3>
            <table style='width: 100%; border-collapse: collapse;'>
        """
        
        for food, count in detections.items():
            calories = KALORI_PER_PORSI[food] * count
                    
            html_text += f"""
            <tr style='border-bottom: 2px solid #F0BB78;'>
                <td style='padding: 10px 0px; font-weight: 600; font-size: 14px;'>{food}</td>
                <td style='padding: 10px 0px; text-align: center; color: #543A14;'>x{count}</td>
                <td style='padding: 10px 0px; text-align: right; color: #543A14; font-weight: 700;'>{calories} kcal</td>
            </tr>
            """
            
        html_text += """
            </table>
        </div>
        """
        self.results_text.setHtml(html_text)
        self.calories_label.setText(f'{total_calories}')
        
    def closeEvent(self, event):
        if self.cap:
            self.cap.release()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    app.setStyle('Fusion')
    
    window = FoodDetectionApp()
    window.show()
    sys.exit(app.exec_())