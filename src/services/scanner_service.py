"""
Scanner Service - Servicio de escaneo de códigos de barras y QR

Detecta y decodifica:
- EAN13 (códigos de barras estándar)
- QR codes
- DataMatrix GS1 (códigos farmacéuticos)
"""

import cv2
from pyzbar import pyzbar
from typing import Optional, Tuple, List
import numpy as np


class ScannerService:
    """
    Servicio de escaneo de códigos
    
    Gestiona la captura de video y detección de códigos
    """
    
    def __init__(self):
        """Inicializa el servicio"""
        self.camera = None
        self.camera_index = 0
    
    def initialize_camera(self, camera_index: int = 0) -> bool:
        """
        Inicializa la cámara - SIN forzar brillo para evitar oscuridad
        
        Args:
            camera_index: Índice de la cámara (0 = default)
            
        Returns:
            True si se inicializó correctamente
        """
        try:
            # Intentar con DirectShow (mejor para Windows)
            self.camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
            self.camera_index = camera_index
            
            if not self.camera.isOpened():
                # Intentar sin DirectShow
                self.camera = cv2.VideoCapture(camera_index)
                
            if not self.camera.isOpened():
                return False
            
            # Configurar resolución alta para mejor detección
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            
            # DEJAR configuración automática de la cámara
            # NO forzar brillo/contraste/exposición
            # La cámara se ajustará sola
            
            # Verificar que funciona
            ret, frame = self.camera.read()
            if not ret or frame is None:
                self.camera.release()
                return False
            
            print(f"✅ Cámara inicializada: {frame.shape[1]}x{frame.shape[0]} px")
            
            return True
            
        except Exception as e:
            print(f"Error al inicializar cámara: {e}")
            return False
    
    def release_camera(self):
        """Libera la cámara"""
        if self.camera is not None:
            self.camera.release()
            self.camera = None
    
    def capture_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Captura un frame de la cámara
        
        Returns:
            Tupla (success, frame)
        """
        if self.camera is None:
            return False, None
        
        try:
            ret, frame = self.camera.read()
            return ret, frame
        except Exception as e:
            print(f"Error al capturar frame: {e}")
            return False, None
    
    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Pre-procesa el frame para mejorar detección
        
        Args:
            frame: Frame original
            
        Returns:
            Frame procesado
        """
        try:
            # Convertir a escala de grises
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Ecualización de histograma SUAVE para mejorar contraste
            gray = cv2.equalizeHist(gray)
            
            # Aplicar desenfoque MUY LIGERO para reducir ruido
            gray = cv2.GaussianBlur(gray, (3, 3), 0)
            
            return gray
            
        except Exception as e:
            print(f"Error al pre-procesar frame: {e}")
            return frame
    
    def detect_codes(self, frame: np.ndarray) -> List[dict]:
        """
        Detecta códigos en un frame con múltiples estrategias
        
        Args:
            frame: Frame de OpenCV
            
        Returns:
            Lista de códigos detectados
        """
        if frame is None:
            return []
        
        try:
            # Estrategia 1: Intentar con imagen original PRIMERO
            detected = pyzbar.decode(frame)
            
            # Estrategia 2: Si no detecta, intentar con imagen procesada
            if not detected:
                processed = self.preprocess_frame(frame)
                detected = pyzbar.decode(processed)
            
            codes = []
            for obj in detected:
                try:
                    # Decodificar datos
                    data = obj.data.decode('utf-8')
                    
                    # Obtener tipo
                    code_type = obj.type
                    
                    # Obtener rectángulo
                    rect = obj.rect
                    
                    codes.append({
                        'type': code_type,
                        'data': data,
                        'rect': (rect.left, rect.top, rect.width, rect.height)
                    })
                    
                    print(f"🎯 ¡Código detectado! {code_type} = {data}")
                    
                except Exception as e:
                    print(f"Error al procesar código: {e}")
                    continue
            
            return codes
            
        except Exception as e:
            print(f"Error al detectar códigos: {e}")
            return []
    
    def draw_codes_on_frame(self, frame: np.ndarray, codes: List[dict]) -> np.ndarray:
        """
        Dibuja los códigos detectados en el frame con rectángulo GRANDE Y VISIBLE
        
        Args:
            frame: Frame de OpenCV
            codes: Lista de códigos detectados
            
        Returns:
            Frame con los códigos dibujados
        """
        if frame is None or not codes:
            return frame
        
        frame_copy = frame.copy()
        
        for code in codes:
            x, y, w, h = code['rect']
            
            # Dibujar rectángulo verde GRUESO
            cv2.rectangle(frame_copy, (x, y), (x + w, y + h), (0, 255, 0), 6)
            
            # Fondo para el texto
            text = f"{code['type']}: {code['data']}"
            (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.0, 3)
            
            # Rectángulo de fondo para texto
            cv2.rectangle(frame_copy, (x, y - text_h - 20), (x + text_w + 10, y - 5), (0, 255, 0), -1)
            
            # Dibujar texto GRANDE
            cv2.putText(
                frame_copy, 
                text, 
                (x + 5, y - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                1.0, 
                (0, 0, 0), 
                3
            )
        
        return frame_copy
    
    def validate_ean13(self, code: str) -> bool:
        """
        Valida un código EAN13
        
        Args:
            code: Código a validar
            
        Returns:
            True si es válido
        """
        if not code or len(code) != 13:
            return False
        
        if not code.isdigit():
            return False
        
        # Validar checksum
        try:
            odd_sum = sum(int(code[i]) for i in range(0, 12, 2))
            even_sum = sum(int(code[i]) for i in range(1, 12, 2))
            
            total = odd_sum + (even_sum * 3)
            checksum = (10 - (total % 10)) % 10
            
            return checksum == int(code[12])
            
        except:
            return False
    
    def is_camera_available(self) -> bool:
        """
        Verifica si hay cámara disponible
        
        Returns:
            True si hay cámara
        """
        if self.camera is not None:
            return self.camera.isOpened()
        return False
    
    @staticmethod
    def list_available_cameras() -> List[int]:
        """
        Lista las cámaras disponibles
        
        Returns:
            Lista de índices de cámaras disponibles
        """
        available = []
        
        print("🔍 Buscando cámaras disponibles...")
        
        # Revisar primeras 10 cámaras posibles
        for i in range(10):
            try:
                # Intentar con DirectShow primero (mejor para Windows)
                cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
                
                if cap is not None and cap.isOpened():
                    # Intentar leer un frame para verificar que funciona
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        available.append(i)
                        print(f"   ✅ Cámara encontrada en índice {i}")
                    cap.release()
                else:
                    cap.release()
                    
            except Exception as e:
                # Ignorar errores al buscar cámaras
                pass
        
        if not available:
            print("   ❌ No se encontraron cámaras disponibles")
        else:
            print(f"   📊 Total de cámaras encontradas: {len(available)}")
        
        return available
