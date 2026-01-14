"""
Scanner Widget - Interfaz de escaneo de códigos

Muestra la cámara en tiempo real y detecta códigos, con opción de entrada manual
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QMessageBox, QFrame, QLineEdit, QInputDialog
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QImage, QPixmap, QFont, QCursor
import cv2
import numpy as np
import warnings

# Suprimir warnings molestos de pyzbar
warnings.filterwarnings('ignore', category=UserWarning)

from ..services.scanner_service import ScannerService


class ScannerWidget(QWidget):
    """
    Widget de escaneo de códigos
    
    Muestra la cámara y detecta códigos en tiempo real
    """
    
    # Señal cuando se detecta un código
    code_detected = Signal(dict)  # Emite {'type': str, 'data': str}
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.scanner = ScannerService()
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.is_scanning = False
        self.last_detected_code = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura la interfaz"""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # ====================================================================
        # TÍTULO
        # ====================================================================
        
        title = QLabel("📷 Escaneo de Códigos de Barras y QR")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #2c3e50;")
        layout.addWidget(title)
        
        # ====================================================================
        # VISTA DE CÁMARA - GRANDE Y VISIBLE
        # ====================================================================
        
        camera_frame = QFrame()
        camera_frame.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: 3px solid #34495e;
                border-radius: 10px;
            }
        """)
        camera_frame.setMinimumHeight(550)
        
        camera_layout = QVBoxLayout(camera_frame)
        camera_layout.setAlignment(Qt.AlignCenter)
        camera_layout.setContentsMargins(20, 20, 20, 20)
        
        # Label de cámara GRANDE
        self.camera_label = QLabel("Presiona 'Iniciar Escaneo' para activar la cámara\no usa 'Entrada Manual' para escribir el código")
        self.camera_label.setAlignment(Qt.AlignCenter)
        self.camera_label.setMinimumSize(900, 500)  # MÁS GRANDE
        self.camera_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 14pt;
                background: transparent;
                border: none;
            }
        """)
        camera_layout.addWidget(self.camera_label)
        
        layout.addWidget(camera_frame)
        
        # ====================================================================
        # INFORMACIÓN DE DETECCIÓN
        # ====================================================================
        
        self.info_label = QLabel("💡 Acerca el código a 10-20cm | Mantén estable 2 segundos | Buena iluminación")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 11pt;
                padding: 10px;
                background-color: #ecf0f1;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.info_label)
        
        # ====================================================================
        # BOTONES
        # ====================================================================
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(15)
        
        self.start_btn = QPushButton("▶️ Iniciar Escaneo")
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 15px 30px;
                font-size: 12pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #229954; }
            QPushButton:disabled {
                background-color: #95a5a6;
                color: #ecf0f1;
            }
        """)
        self.start_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.start_btn.clicked.connect(self.start_scanning)
        buttons_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("⏹️ Detener")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 15px 30px;
                font-size: 12pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c0392b; }
            QPushButton:disabled {
                background-color: #95a5a6;
                color: #ecf0f1;
            }
        """)
        self.stop_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.stop_btn.clicked.connect(self.stop_scanning)
        self.stop_btn.setEnabled(False)
        buttons_layout.addWidget(self.stop_btn)
        
        self.manual_btn = QPushButton("⌨️ Entrada Manual")
        self.manual_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 15px 30px;
                font-size: 12pt;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)
        self.manual_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self.manual_btn.clicked.connect(self.manual_entry)
        buttons_layout.addWidget(self.manual_btn)
        
        layout.addLayout(buttons_layout)
        
        # ====================================================================
        # INSTRUCCIONES
        # ====================================================================
        
        instructions = QLabel(
            "📋 <b>Tipos de códigos soportados:</b><br>"
            "• EAN13 (códigos de barras estándar de 13 dígitos)<br>"
            "• QR Codes<br>"
            "• DataMatrix GS1 (códigos farmacéuticos)<br>"
            "• <b>Entrada manual de códigos EAN13 (RECOMENDADO - más rápido)</b>"
        )
        instructions.setStyleSheet("""
            QLabel {
                color: #34495e;
                font-size: 10pt;
                padding: 15px;
                background-color: #f8f9fa;
                border: 1px solid #dcdcdc;
                border-radius: 5px;
            }
        """)
        layout.addWidget(instructions)
    
    def start_scanning(self):
        """Inicia el escaneo"""
        try:
            # Verificar cámaras disponibles
            cameras = ScannerService.list_available_cameras()
            
            if not cameras:
                QMessageBox.warning(
                    self,
                    "❌ No se detectó ninguna cámara",
                    "<b>No se encontró ninguna cámara web disponible.</b><br><br>"
                    "<b>Alternativa:</b> Usa el botón '⌨️ Entrada Manual' para escribir el código."
                )
                return
            
            print(f"📷 Inicializando cámara {cameras[0]}...")
            
            # Inicializar cámara
            if not self.scanner.initialize_camera(cameras[0]):
                QMessageBox.critical(
                    self,
                    "Error",
                    f"No se pudo inicializar la cámara #{cameras[0]}.\n\n"
                    "Alternativa: Usa 'Entrada Manual'."
                )
                return
            
            print("✅ Cámara inicializada correctamente")
            
            # Iniciar timer
            self.timer.start(30)  # ~33 FPS
            self.is_scanning = True
            
            # Actualizar UI
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.manual_btn.setEnabled(False)
            self.info_label.setText("🔍 Escaneando... Acerca el código a 10-20cm y mantén estable")
            self.info_label.setStyleSheet("""
                QLabel {
                    color: white;
                    font-size: 11pt;
                    padding: 10px;
                    background-color: #27ae60;
                    border-radius: 5px;
                }
            """)
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self, 
                "Error", 
                f"Error al iniciar escaneo:\n\n{str(e)}"
            )
    
    def stop_scanning(self):
        """Detiene el escaneo"""
        self.timer.stop()
        self.scanner.release_camera()
        self.is_scanning = False
        
        # Actualizar UI
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.manual_btn.setEnabled(True)
        self.camera_label.setText("Presiona 'Iniciar Escaneo' para activar la cámara\no usa 'Entrada Manual'")
        self.camera_label.setPixmap(QPixmap())
        self.info_label.setText("💡 Escaneo detenido")
        self.info_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 11pt;
                padding: 10px;
                background-color: #ecf0f1;
                border-radius: 5px;
            }
        """)
    
    def manual_entry(self):
        """Entrada manual de código"""
        text, ok = QInputDialog.getText(
            self,
            "⌨️ Entrada Manual de Código",
            "Escribe el código EAN13 (13 dígitos):\n\n"
            "Ejemplo: 8470001234567",
            QLineEdit.Normal
        )
        
        if ok and text:
            # Limpiar espacios
            text = text.strip()
            
            # Validar que sea numérico
            if not text.isdigit():
                QMessageBox.warning(
                    self,
                    "Código inválido",
                    "El código debe contener solo números.\n\n"
                    f"Recibido: {text}"
                )
                return
            
            # Validar longitud EAN13
            if len(text) != 13:
                QMessageBox.warning(
                    self,
                    "Código inválido",
                    f"Un código EAN13 debe tener exactamente 13 dígitos.\n\n"
                    f"Tu código tiene {len(text)} dígitos: {text}"
                )
                return
            
            # Validar checksum EAN13
            if not self.scanner.validate_ean13(text):
                response = QMessageBox.question(
                    self,
                    "Checksum inválido",
                    f"El código {text} no tiene un checksum válido.\n\n"
                    "¿Deseas continuar de todos modos?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No
                )
                
                if response == QMessageBox.No:
                    return
            
            # Emitir código detectado
            self.code_detected.emit({
                'type': 'EAN13',
                'data': text
            })
            
            self.info_label.setText(f"✅ Código manual ingresado: {text}")
            self.info_label.setStyleSheet("""
                QLabel {
                    color: white;
                    font-size: 11pt;
                    padding: 10px;
                    background-color: #2ecc71;
                    border-radius: 5px;
                    font-weight: bold;
                }
            """)
    
    def update_frame(self):
        """Actualiza el frame de la cámara con visualización GRANDE"""
        try:
            # Capturar frame
            ret, frame = self.scanner.capture_frame()
            
            if not ret or frame is None:
                return
            
            # Detectar códigos
            codes = self.scanner.detect_codes(frame)
            
            # Si se detectó un código
            if codes:
                code = codes[0]
                
                # Evitar detecciones repetidas
                if self.last_detected_code != code['data']:
                    self.last_detected_code = code['data']
                    
                    print(f"✅ ¡CÓDIGO DETECTADO! {code['type']} = {code['data']}")
                    
                    # Emitir señal
                    self.code_detected.emit({
                        'type': code['type'],
                        'data': code['data']
                    })
                    
                    # Actualizar info
                    self.info_label.setText(f"✅ Código detectado: {code['data']}")
                    self.info_label.setStyleSheet("""
                        QLabel {
                            color: white;
                            font-size: 11pt;
                            padding: 10px;
                            background-color: #2ecc71;
                            border-radius: 5px;
                            font-weight: bold;
                        }
                    """)
            
            # Dibujar códigos detectados
            frame = self.scanner.draw_codes_on_frame(frame, codes)
            
            # Convertir a QImage
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            qt_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
            
            # Crear pixmap
            pixmap = QPixmap.fromImage(qt_image)
            
            # Escalar al TAMAÑO COMPLETO del label manteniendo aspecto
            label_size = self.camera_label.size()
            scaled_pixmap = pixmap.scaled(
                label_size.width() - 40,  # Pequeño margen
                label_size.height() - 40,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            
            # Mostrar centrado
            self.camera_label.setPixmap(scaled_pixmap)
            
        except Exception as e:
            print(f"Error al actualizar frame: {e}")
    
    def closeEvent(self, event):
        """Limpia al cerrar"""
        if self.is_scanning:
            self.stop_scanning()
        event.accept()
