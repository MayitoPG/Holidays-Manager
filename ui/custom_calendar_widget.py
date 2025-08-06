from PySide6.QtWidgets import QCalendarWidget
from PySide6.QtCore import Qt, QDate, QRect, QPoint
from PySide6.QtGui import QPainter, QColor, QFont
from datetime import date
from typing import Dict, List, Tuple


class CustomCalendarWidget(QCalendarWidget):
    """Calendario personalizado que muestra iniciales de empleados en vacaciones"""
    
    def __init__(self):
        super().__init__()
        self.vacation_data = {}  # Diccionario para almacenar datos de vacaciones por fecha
        
        # Deshabilitar completamente el cambio de mes con la rueda del ratón
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    
    def set_vacation_data(self, vacation_data: Dict[date, List[Tuple[str, str]]]):
        """Establece los datos de vacaciones para mostrar"""
        self.vacation_data = vacation_data
        self.update()  # Forzar redibujado
    
    def dateFromPos(self, pos: QPoint) -> QDate:
        """Obtiene la fecha correspondiente a una posición del mouse"""
        # Obtener el índice del item en la posición dada
        index = self.hitTest(pos)
        if index >= 0:
            # Convertir el índice a fecha
            return self.dateFromIndex(index)
        return QDate()
    
    def dateFromIndex(self, index: int) -> QDate:
        """Convierte un índice de item a QDate"""
        # Obtener el año y mes actuales
        current_date = self.selectedDate()
        year = current_date.year()
        month = current_date.month()
        
        # Obtener el primer día del mes
        first_day = QDate(year, month, 1)
        
        # Calcular el día de la semana del primer día (0 = domingo, 6 = sábado)
        first_day_of_week = first_day.dayOfWeek() - 1  # Ajustar a 0-6
        
        # Calcular el día del mes basado en el índice
        # Los índices 0-6 son los días de la semana (domingo-sábado)
        # Los índices 7+ son los días del mes
        if index >= 7:  # Es un día del mes
            day_of_month = index - 6 + first_day_of_week
            return QDate(year, month, day_of_month)
        
        return QDate()
    
    def wheelEvent(self, event):
        """Deshabilitar el cambio de mes con la rueda del ratón"""
        # Completamente ignorar el evento de la rueda del ratón
        event.ignore()
        return
    
    def keyPressEvent(self, event):
        """Manejar eventos de teclado para evitar cambios de mes no deseados"""
        # Permitir solo navegación con flechas y teclas específicas
        if event.key() in [Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down]:
            super().keyPressEvent(event)
        else:
            event.ignore()
    
    def paintCell(self, painter: QPainter, rect, qdate: QDate):
        """Pinta una celda del calendario con información personalizada"""
        # Llamar al método original para pintar la celda base
        super().paintCell(painter, rect, qdate)
        
        # Convertir QDate a date de Python
        python_date = qdate.toPython()
        
        # Verificar si hay vacaciones para esta fecha
        if python_date in self.vacation_data:
            approved_employees = [(name, status) for name, status in self.vacation_data[python_date] if status == "approved"]
            pending_employees = [(name, status) for name, status in self.vacation_data[python_date] if status == "pending"]
            
            # Si hay tanto aprobadas como pendientes, usar indicadores en esquinas
            if approved_employees and pending_employees:
                # Configurar fuente para las iniciales
                painter.setFont(QFont("Arial", 7, QFont.Weight.Bold))
                painter.setPen(QColor(255, 255, 255))  # Texto blanco
                
                # Indicador amarillo pequeño en esquina superior izquierda para pendientes
                if pending_employees:
                    pending_texts = []
                    for name, status in pending_employees:
                        pending_texts.append(name.upper())
                    
                    pending_display = ", ".join(pending_texts)
                    # Pintar fondo amarillo pequeño en esquina superior izquierda
                    small_indicator_size = 16
                    yellow_rect = QRect(rect.x() + 2, rect.y() + 2, small_indicator_size, small_indicator_size)
                    painter.fillRect(yellow_rect, QColor(255, 193, 7))  # Amarillo
                    
                    # Texto en el indicador amarillo
                    yellow_text_rect = yellow_rect.adjusted(1, 1, -1, -1)
                    painter.drawText(yellow_text_rect, Qt.AlignmentFlag.AlignCenter, pending_display)
                
                # Indicador verde grande en esquina inferior derecha para aprobadas
                if approved_employees:
                    approved_texts = []
                    for name, status in approved_employees:
                        approved_texts.append(name.upper())
                    
                    approved_display = ", ".join(approved_texts)
                    # Pintar fondo verde grande en esquina inferior derecha
                    large_indicator_size = 24
                    green_rect = QRect(rect.x() + rect.width() - large_indicator_size - 2, rect.y() + rect.height() - large_indicator_size - 2, large_indicator_size, large_indicator_size)
                    painter.fillRect(green_rect, QColor(76, 175, 80))  # Verde
                    
                    # Texto en el indicador verde
                    green_text_rect = green_rect.adjusted(1, 1, -1, -1)
                    painter.drawText(green_text_rect, Qt.AlignmentFlag.AlignCenter, approved_display)
                
            else:
                # Caso normal: solo aprobadas o solo pendientes
                all_employees = approved_employees + pending_employees
                
                if all_employees:
                    # Configurar el pincel para el texto
                    painter.setPen(QColor(255, 255, 255))  # Texto blanco
                    painter.setFont(QFont("Arial", 8, QFont.Weight.Bold))
                    
                    # Crear texto con iniciales
                    employee_texts = []
                    for name, status in all_employees:
                        employee_texts.append(name.upper())
                    
                    # Unir las iniciales
                    display_text = ", ".join(employee_texts)
                    
                    # Calcular posición para el texto (esquina inferior derecha)
                    text_rect = rect.adjusted(2, rect.height() - 20, -2, -2)
                    
                    # Pintar el texto
                    painter.drawText(text_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom, display_text) 