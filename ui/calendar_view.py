from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                QComboBox, QDateEdit, QMessageBox, QFrame, QSizePolicy, 
                                QLineEdit, QCompleter, QToolTip)
from PySide6.QtCore import Qt, QDate, Signal, QTimer, QStringListModel, QRect
from PySide6.QtGui import QColor, QPalette, QFont, QTextCharFormat
from datetime import date, datetime, timedelta
from typing import Dict, List, Tuple, Optional
from models.employee import Employee, Vacation
from backend.vacation_logic import VacationManager
from PySide6.QtWidgets import QApplication # Added for QApplication.keyboardModifiers()
from PySide6.QtWidgets import QCalendarWidget # Added for QCalendarWidget

# Importar las clases separadas
from ui.custom_calendar_widget import CustomCalendarWidget
from ui.vacation_list_view import VacationListView
from ui.vacation_dialog import VacationDialog


class VacationCalendarWidget(QWidget):
    """Widget principal que contiene el calendario y controles para gestionar vacaciones"""
    
    vacation_created = Signal()  # Señal emitida cuando se crea una vacación
    employee_added = Signal()    # Señal emitida cuando se agrega un empleado
    
    def __init__(self, vacation_manager: VacationManager):
        super().__init__()
        self.vacation_manager = vacation_manager
        self.current_employee = None
        self.selected_start_date = None
        self.selected_end_date = None
        self._refreshing = False
        self._last_mouse_move_time = 0
        self._current_month = None  # Para rastrear el mes actual
        self._last_checked_date = None  # Para rastrear la última fecha verificada
        
        self.setup_ui()
        self.setup_connections()
        self.refresh_employees()
        self.refresh_calendar()
        
        # Inicializar el mes actual
        self._current_month = self.calendar.selectedDate().month()
        self._last_checked_date = self.calendar.selectedDate()
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        # Layout principal con mejor distribución
        main_layout = QVBoxLayout()
        main_layout.setSpacing(4)  # Espaciado moderado
        main_layout.setContentsMargins(4, 4, 4, 4)  # Márgenes moderados
        
        # Panel superior ultra-compacto
        top_panel = QFrame()
        top_panel.setMaximumHeight(45)  # Altura muy reducida
        top_panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 2px;
            }
        """)
        top_layout = QHBoxLayout(top_panel)
        top_layout.setSpacing(4)  # Espaciado mínimo
        top_layout.setContentsMargins(4, 2, 4, 2)  # Márgenes mínimos
        
        # Selector de empleado con autocompletado - más compacto
        self.employee_label = QLabel("👤 Empleado:")
        self.employee_label.setStyleSheet("font-weight: bold; color: #495057; font-size: 10px;")
        
        # Campo de autocompletado para empleados - más compacto
        self.employee_combo = QLineEdit()
        self.employee_combo.setPlaceholderText("Buscar empleado...")
        self.employee_combo.setMinimumWidth(120)  # Ancho reducido
        self.employee_combo.setMaximumWidth(200)  # Ancho máximo reducido
        self.employee_combo.setStyleSheet("""
            QLineEdit {
                border: 1px solid #e9ecef;
                border-radius: 3px;
                padding: 2px 4px;
                background-color: white;
                font-size: 10px;
                min-height: 18px;
            }
            QLineEdit:focus {
                border-color: #007bff;
                outline: none;
            }
        """)
        
        # Crear el autocompletador
        self.employee_completer = QCompleter()
        self.employee_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.employee_completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.employee_completer.setMaxVisibleItems(8)
        
        # Aplicar estilos al popup del autocompletador
        self.employee_completer.popup().setStyleSheet("""
            QAbstractItemView {
                background-color: white;
                border: 1px solid #ced4da;
                border-radius: 4px;
                color: #495057;
                font-size: 10px;
                padding: 3px;
                selection-background-color: #007bff;
                selection-color: white;
            }
            QAbstractItemView::item {
                padding: 4px;
                border-radius: 2px;
            }
            QAbstractItemView::item:hover {
                background-color: #e9ecef;
                color: #495057;
            }
            QAbstractItemView::item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
        
        self.employee_combo.setCompleter(self.employee_completer)
        
        # Botones ultra-compactos
        self.create_vacation_btn = QPushButton("✅ Crear")
        self.create_vacation_btn.setEnabled(False)
        self.create_vacation_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 3px 6px;
                font-size: 10px;
                font-weight: bold;
                min-height: 18px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:disabled {
                background-color: #6c757d;
                color: #adb5bd;
            }
        """)
        
        self.clear_selection_btn = QPushButton("🔄 Limpiar")
        self.clear_selection_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 3px 6px;
                font-size: 10px;
                font-weight: bold;
                min-height: 18px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        # Agregar elementos al panel superior
        top_layout.addWidget(self.employee_label)
        top_layout.addWidget(self.employee_combo)
        top_layout.addWidget(self.create_vacation_btn)
        top_layout.addWidget(self.clear_selection_btn)
        top_layout.addStretch()
        
        # CALENDARIO PRINCIPAL - Más cuadrado y prominente
        calendar_container = QFrame()
        calendar_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 6px;
            }
        """)
        calendar_layout = QVBoxLayout(calendar_container)
        calendar_layout.setSpacing(3)  # Espaciado equilibrado para aspecto más cuadrado
        
        # Título del calendario ultra-compacto
        calendar_title = QLabel("📅 Calendario de Vacaciones")
        calendar_title.setStyleSheet("""
            font-size: 12px; 
            font-weight: bold; 
            color: #495057; 
            margin-bottom: 2px;
            text-align: center;
        """)
        calendar_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Instrucciones ultra-compactas
        instructions = QLabel("💡 Selecciona empleado → Clic inicio → Shift+Clic fin")
        instructions.setStyleSheet("""
            font-size: 9px; 
            color: #6c757d; 
            font-style: italic;
            text-align: center;
        """)
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Calendario más cuadrado y compacto
        self.calendar = CustomCalendarWidget()
        self.calendar.setGridVisible(True)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar.setMinimumHeight(320)  # Altura aumentada para hacerlo más cuadrado
        self.calendar.setMaximumHeight(380)  # Altura máxima aumentada para proporción más cuadrada
        self.calendar.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.calendar.setMouseTracking(True)
        self.calendar.setNavigationBarVisible(True)
        self.calendar.setStyleSheet("""
            QCalendarWidget {
                background-color: white;
                border: 1px solid #e9ecef;
                border-radius: 6px;
                font-size: 11px;
            }
            QCalendarWidget QAbstractItemView:enabled {
                background-color: white;
                color: #495057;
                selection-background-color: #007bff;
                selection-color: white;
                font-size: 11px;
            }
            QCalendarWidget QAbstractItemView:disabled {
                background-color: #f8f9fa;
                color: #adb5bd;
            }
            /* Deshabilitar cambio de mes con mouse */
            QCalendarWidget QToolButton {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 3px;
                font-size: 10px;
                color: #495057;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #e9ecef;
            }
            QCalendarWidget QToolButton:pressed {
                background-color: #dee2e6;
            }
            /* Estilo para el título del mes y año */
            QCalendarWidget QWidget#qt_calendar_navigationbar {
                background-color: #f8f9fa;
                color: #495057;
                font-weight: bold;
                font-size: 12px;
            }
            QCalendarWidget QLabel {
                color: #495057;
                font-weight: bold;
                font-size: 12px;
            }
        """)
        
        calendar_layout.addWidget(calendar_title)
        calendar_layout.addWidget(instructions)
        calendar_layout.addWidget(self.calendar)
        
        # Panel inferior compacto pero funcional para información
        info_panel = QFrame()
        info_panel.setMinimumHeight(100)  # Altura mínima aumentada para que se vea toda la información
        info_panel.setMaximumHeight(120)  # Altura máxima controlada
        info_panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 4px;
            }
        """)
        info_layout = QVBoxLayout(info_panel)
        info_layout.setSpacing(2)  # Espaciado mínimo entre elementos
        info_layout.setContentsMargins(4, 4, 4, 4)  # Márgenes mínimos
        
        self.employee_name_label = QLabel("👤 Seleccione un empleado")
        self.employee_name_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))  # Tamaño moderado
        self.employee_name_label.setStyleSheet("""
            color: #495057; 
            margin-bottom: 2px;
            padding: 1px;
        """)
        
        self.vacation_info_label = QLabel("")
        self.vacation_info_label.setWordWrap(True)
        self.vacation_info_label.setMinimumHeight(60)  # Altura mínima aumentada para que se vea toda la información
        self.vacation_info_label.setMaximumHeight(80)  # Altura máxima controlada
        self.vacation_info_label.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                padding: 3px;
                font-size: 10px;
                line-height: 1.1;  /* Espaciado mínimo entre líneas */
                color: #495057;
                margin: 1px;
            }
        """)
        
        info_layout.addWidget(self.employee_name_label)
        info_layout.addWidget(self.vacation_info_label)
        
        # Layout principal con proporciones optimizadas para calendario más cuadrado
        main_layout.addWidget(top_panel, 1)      # 1 parte para controles (ultra-compacto)
        main_layout.addWidget(calendar_container, 15)  # 15 partes para el calendario (más cuadrado y prominente)
        main_layout.addWidget(info_panel, 2)     # 2 partes para información (funcional)
        
        self.setLayout(main_layout)
    
    def on_month_changed(self, year=None, month=None):
        """Maneja específicamente el cambio de mes en el calendario"""
        # En PySide6, currentPageChanged puede tener diferentes firmas
        if year is not None and month is not None:
            # Nueva firma: currentPageChanged(year, month)
            current_month = month
            current_year = year
        else:
            # Firma antigua: currentPageChanged()
            current_date = self.calendar.selectedDate()
            current_month = current_date.month()
            current_year = current_date.year()
        
        # Verificar si realmente cambió el mes
        if self._current_month != current_month:
            print(f"📅 Evento currentPageChanged detectó cambio de mes: {self._current_month} -> {current_month}")
            self._current_month = current_month
            
            # Limpiar cualquier selección previa que pueda estar interfiriendo
            self.selected_start_date = None
            self.selected_end_date = None
            
            # Forzar actualización inmediata con el mes correcto
            self.force_immediate_update_with_month(current_month, current_year)
    
    def force_immediate_update_with_month(self, month, year):
        """Fuerza una actualización inmediata del calendario para un mes específico"""
        print(f"⚡ Actualización inmediata del calendario para {month}/{year}...")
        
        # Limpiar completamente todos los formatos
        self.clear_all_calendar_formats()
        
        # Refrescar el calendario inmediatamente con el mes correcto
        self.refresh_calendar(target_month=month, target_year=year)
        
        # Forzar actualización visual
        self.calendar.update()
    
    def setup_connections(self):
        """Configura las conexiones de señales"""
        self.employee_combo.textChanged.connect(self.on_employee_changed)
        self.create_vacation_btn.clicked.connect(self.create_vacation)
        self.clear_selection_btn.clicked.connect(self.clear_selection)
        # Conectar el clic del calendario solo para selección de fechas (no para mostrar detalles)
        self.calendar.installEventFilter(self)
        self.calendar.clicked.connect(self.on_calendar_clicked)
        # Conectar doble clic para selección rápida
        self.calendar.activated.connect(self.on_calendar_double_clicked)
        # Conectar el cambio de mes para actualizar el calendario
        self.calendar.currentPageChanged.connect(self.on_month_changed)
        # Conectar el cambio de fecha seleccionada
        self.calendar.selectionChanged.connect(self.on_date_selection_changed)
        
        # Configurar eventos de mouse para tooltips usando eventFilter
        self.calendar.installEventFilter(self)
        
        # Agregar un timer para verificar cambios de mes periódicamente (más frecuente)
        self._month_check_timer = QTimer()
        self._month_check_timer.timeout.connect(self.check_month_change)
        self._month_check_timer.start(100)  # Verificar cada 100ms para mayor responsividad
        
        # Agregar un timer adicional para verificar cambios después de clics
        self._click_check_timer = QTimer()
        self._click_check_timer.setSingleShot(True)
        self._click_check_timer.timeout.connect(self.check_month_change)
    
    def on_date_selection_changed(self):
        """Maneja el cambio de fecha seleccionada en el calendario"""
        current_date = self.calendar.selectedDate()
        current_month = current_date.month()
        
        # Verificar si el mes cambió
        if self._current_month != current_month:
            print(f"📅 Selección de fecha detectó cambio de mes: {self._current_month} -> {current_month}")
            self._current_month = current_month
            
            # Limpiar cualquier selección previa que pueda estar interfiriendo
            self.selected_start_date = None
            self.selected_end_date = None
            
            # Forzar actualización inmediata
            self.force_immediate_update()
    
    def check_month_change(self):
        """Verifica si el mes ha cambiado y actualiza si es necesario"""
        current_date = self.calendar.selectedDate()
        
        # Verificar si la fecha cambió (mes o año)
        if self._last_checked_date != current_date:
            current_month = current_date.month()
            last_month = self._last_checked_date.month() if self._last_checked_date else None
            
            if self._current_month != current_month:
                print(f"🔄 Timer detectó cambio de mes: {self._current_month} -> {current_month}")
                self._current_month = current_month
                
                # Limpiar cualquier selección previa que pueda estar interfiriendo
                self.selected_start_date = None
                self.selected_end_date = None
                
                # Forzar actualización inmediata
                self.force_immediate_update()
            
            # Actualizar la fecha de verificación
            self._last_checked_date = current_date
    
    def force_immediate_update(self):
        """Fuerza una actualización inmediata del calendario sin delays"""
        print(f"⚡ Actualización inmediata del calendario...")
        
        # Limpiar completamente todos los formatos
        self.clear_all_calendar_formats()
        
        # Refrescar el calendario inmediatamente
        self.refresh_calendar()
        
        # Forzar actualización visual
        self.calendar.update()
    
    def refresh_employees(self):
        """Actualiza la lista de empleados en el autocompletador"""
        employees = self.vacation_manager.db_manager.get_all_employees()
        employee_names = [f"{employee.name} - {employee.position}" for employee in employees]
        
        # Crear modelo para el autocompletador
        model = QStringListModel(employee_names)
        self.employee_completer.setModel(model)
        
        # Conectar el autocompletador
        self.employee_completer.activated.connect(self.on_employee_selected)
        
        # Guardar referencia a los empleados
        self.employees = employees
    
    def on_employee_changed(self):
        """Maneja el cambio de empleado seleccionado"""
        employee_text = self.employee_combo.text()
        if employee_text:
            # Buscar el empleado por nombre
            employees = self.vacation_manager.db_manager.get_all_employees()
            for employee in employees:
                if f"{employee.name} - {employee.position}" == employee_text:
                    self.current_employee = employee
                    self.update_employee_info()
                    return
            
            # Si no se encuentra, limpiar
            self.current_employee = None
            self.update_employee_info()
        else:
            self.current_employee = None
            self.update_employee_info()
    
    def clear_calendar_formats(self):
        """Limpia completamente todos los formatos del calendario"""
        # Crear un formato completamente transparente
        clear_format = QTextCharFormat()
        clear_format.setBackground(QColor(255, 255, 255, 0))  # Transparente
        clear_format.setForeground(QColor(0, 0, 0))  # Color de texto normal
        clear_format.setFontWeight(QFont.Weight.Normal)
        
        # Limpiar todos los formatos del calendario de manera más agresiva
        # Primero limpiar el formato general
        self.calendar.setDateTextFormat(QDate(), clear_format)
        
        # Luego limpiar todos los días posibles del año actual
        current_date = self.calendar.selectedDate()
        year = current_date.year()
        
        # Limpiar todos los meses del año para asegurar que no queden formatos residuales
        for month in range(1, 13):
            for day in range(1, 32):  # Máximo 31 días
                try:
                    qdate = QDate(year, month, day)
                    if qdate.isValid():
                        self.calendar.setDateTextFormat(qdate, clear_format)
                except:
                    pass  # Ignorar fechas inválidas
        
        # También limpiar el año anterior y siguiente por si acaso
        for year_offset in [-1, 1]:
            for month in range(1, 13):
                for day in range(1, 32):
                    try:
                        qdate = QDate(year + year_offset, month, day)
                        if qdate.isValid():
                            self.calendar.setDateTextFormat(qdate, clear_format)
                    except:
                        pass
    
    def force_calendar_update(self):
        """Fuerza una actualización completa del calendario"""
        print(f"🔄 Forzando actualización del calendario...")
        
        # Limpiar completamente todos los formatos
        self.clear_calendar_formats()
        
        # Forzar actualización visual
        self.calendar.update()
        
        # Refrescar el calendario después de un pequeño delay
        QTimer.singleShot(100, self.refresh_calendar)
    
    def clear_all_calendar_formats(self):
        """Limpia TODOS los formatos del calendario de manera más agresiva"""
        print(f"🧹 Limpiando todos los formatos del calendario...")
        
        # Crear un formato completamente limpio (sin color de fondo)
        clear_format = QTextCharFormat()
        clear_format.setBackground(QColor(255, 255, 255))  # Fondo blanco
        clear_format.setForeground(QColor(0, 0, 0))  # Color de texto normal
        clear_format.setFontWeight(QFont.Weight.Normal)
        
        # Limpiar el formato general
        self.calendar.setDateTextFormat(QDate(), clear_format)
        
        # Limpiar TODOS los días posibles de varios años
        current_date = self.calendar.selectedDate()
        year = current_date.year()
        
        # Limpiar años anterior, actual y siguiente
        for year_offset in [-1, 0, 1]:
            for month in range(1, 13):
                for day in range(1, 32):
                    try:
                        qdate = QDate(year + year_offset, month, day)
                        if qdate.isValid():
                            # Usar un formato completamente limpio (fondo blanco)
                            clean_format = QTextCharFormat()
                            clean_format.setBackground(QColor(255, 255, 255))  # Fondo blanco
                            clean_format.setForeground(QColor(0, 0, 0))  # Color de texto normal
                            clean_format.setFontWeight(QFont.Weight.Normal)
                            self.calendar.setDateTextFormat(qdate, clean_format)
                    except:
                        pass
        
        # Forzar actualización visual inmediata
        self.calendar.update()
        print(f"✅ Limpieza completa realizada")
    
    def refresh_calendar(self, target_month=None, target_year=None):
        """Actualiza el calendario con las vacaciones actuales"""
        # Protección contra bucles infinitos
        if hasattr(self, '_refreshing') and self._refreshing:
            return
        self._refreshing = True
        
        try:
            # Limpiar colores anteriores de manera más efectiva
            self.clear_all_calendar_formats()
            
            # Obtener vacaciones del mes actual o del mes especificado
            if target_month is not None and target_year is not None:
                year = target_year
                month = target_month
            else:
                current_date = self.calendar.selectedDate()
                year = current_date.year()
                month = current_date.month()
            
            print(f"🔄 Actualizando calendario para {month}/{year}")
            
            vacations_by_date = self.vacation_manager.get_vacations_for_month(year, month)
            
            # Diccionario para almacenar tooltips por fecha
            tooltips_by_date = {}
            
            # Aplicar colores a las fechas con vacaciones
            for vacation_date, employees in vacations_by_date.items():
                qdate = QDate(vacation_date.year, vacation_date.month, vacation_date.day)
                
                # Separar empleados por estado
                approved_employees = [(name, status) for name, status in employees if status == "approved"]
                pending_employees = [(name, status) for name, status in employees if status == "pending"]
                
                # Si no hay vacaciones activas, continuar
                if not approved_employees and not pending_employees:
                    continue
                
                # Crear formato con color de fondo
                date_format = QTextCharFormat()
                
                # Determinar color según las vacaciones
                if len(approved_employees) > 1:
                    # Múltiples empleados con vacaciones aprobadas - ROJO
                    date_format.setBackground(QColor(244, 67, 54))  # Rojo
                    date_format.setForeground(QColor(255, 255, 255))  # Blanco
                elif len(approved_employees) == 1 and len(pending_employees) == 0:
                    # Un empleado con vacaciones aprobadas - VERDE
                    date_format.setBackground(QColor(76, 175, 80))  # Verde
                    date_format.setForeground(QColor(255, 255, 255))  # Blanco
                elif len(pending_employees) >= 1:
                    # Al menos un empleado con vacaciones pendientes - AMARILLO
                    date_format.setBackground(QColor(255, 193, 7))  # Amarillo
                    date_format.setForeground(QColor(0, 0, 0))  # Negro
                
                date_format.setFontWeight(QFont.Weight.Bold)
                
                # Crear tooltip detallado
                tooltip_parts = []
                if approved_employees:
                    approved_names = [f"✅ {name}" for name, _ in approved_employees]
                    tooltip_parts.append("Aprobadas: " + ", ".join(approved_names))
                if pending_employees:
                    pending_names = [f"⏳ {name}" for name, _ in pending_employees]
                    tooltip_parts.append("Pendientes: " + ", ".join(pending_names))
                
                tooltip_text = f"📅 {vacation_date.strftime('%d/%m/%Y')}\n\n" + "\n".join(tooltip_parts)
                
                # Almacenar tooltip para esta fecha
                tooltips_by_date[vacation_date] = tooltip_text
                
                # Aplicar el formato al calendario
                self.calendar.setDateTextFormat(qdate, date_format)
            
            # Configurar los datos de vacaciones en el calendario personalizado
            self.calendar.set_vacation_data(vacations_by_date)
            
            # Configurar tooltips personalizados para cada fecha
            self.setup_calendar_tooltips(tooltips_by_date)
            
            # Forzar actualización visual del calendario
            self.calendar.update()
            
            print(f"✅ Calendario actualizado para {month}/{year} - {len(vacations_by_date)} fechas con vacaciones")
            
        finally:
            self._refreshing = False
    
    def setup_calendar_tooltips(self, tooltips_by_date):
        """Configura tooltips personalizados para las fechas del calendario"""
        # Crear un diccionario para almacenar los tooltips
        self.calendar_tooltips = tooltips_by_date
        
        # No configurar tooltip estándar del calendario para evitar conflictos
        # self.calendar.setToolTip("Pasa el mouse sobre las fechas para ver información de vacaciones")
        
        # NO conectar el evento de cambio de mes aquí, ya se conecta en setup_connections
        # self.calendar.currentPageChanged.connect(self.refresh_calendar)
    
    def eventFilter(self, source, event):
        """Maneja los eventos de mouse para mostrar tooltips personalizados y detectar cambios de mes"""
        if source == self.calendar:
            # Detectar cambios de mes a través de eventos de navegación
            if event.type() == event.Type.KeyPress:
                # Detectar teclas de navegación que cambian el mes
                if event.key() in [Qt.Key.Key_Left, Qt.Key.Key_Right, Qt.Key.Key_Up, Qt.Key.Key_Down]:
                    # Programar verificación de cambio de mes después del evento
                    self._click_check_timer.start(150)
            
            # Bloquear eventos de rueda del ratón
            if event.type() == event.Type.Wheel:
                return True  # Bloquear completamente el evento
            
            if event.type() == event.Type.MouseMove:
                # Throttling: solo procesar cada 100ms
                import time
                current_time = time.time()
                if current_time - self._last_mouse_move_time < 0.1:
                    return False
                self._last_mouse_move_time = current_time
                
                self.calendar_mouse_move(event)
                return False
            
            elif event.type() == event.Type.Leave:
                self.calendar_leave(event)
                return False
            
            # Detectar clics en botones de navegación del calendario
            elif event.type() == event.Type.MouseButtonPress:
                # Programar verificación de cambio de mes después del clic con más delay
                self._click_check_timer.start(300)
        
        return super().eventFilter(source, event)
    
    def calendar_mouse_move(self, event):
        """Maneja el movimiento del mouse sobre el calendario"""
        try:
            pos = event.pos()
            qdate = self.calendar.dateFromPos(pos)
            
            if qdate and qdate.isValid():
                python_date = qdate.toPython()
                if hasattr(self, 'calendar_tooltips') and python_date in self.calendar_tooltips:
                    QToolTip.showText(event.globalPos(), self.calendar_tooltips[python_date])
                else:
                    QToolTip.hideText()
            else:
                QToolTip.hideText()
        except Exception as e:
            # En caso de error, simplemente ocultar el tooltip
            QToolTip.hideText()
    
    def calendar_leave(self, event):
        """Maneja cuando el mouse sale del calendario"""
        QToolTip.hideText()
    
    def on_calendar_clicked(self, qdate):
        """Maneja el clic en una fecha del calendario"""
        # Verificar si el mes cambió y actualizar si es necesario
        current_month = qdate.month()
        if self._current_month != current_month:
            print(f"📅 Clic detectó cambio de mes: {self._current_month} -> {current_month}")
            self._current_month = current_month
            self.force_immediate_update()
        
        # Si no hay empleado seleccionado, mostrar información del día
        if not self.current_employee:
            self.show_day_information(qdate.toPython())
            return
        
        # Verificar si se está presionando Shift para selección de rango
        modifiers = QApplication.keyboardModifiers()
        if modifiers == Qt.KeyboardModifier.ShiftModifier:
            # Selección de rango con Shift
            if not self.selected_start_date:
                self.selected_start_date = qdate.toPython()
                # Usar vacation_info_label en lugar de selection_info_label
                self.vacation_info_label.setText(f"📅 Fecha inicial seleccionada: {self.selected_start_date.strftime('%d/%m/%Y')}\n\nPresiona Shift+Click en otra fecha para completar el rango")
            else:
                self.selected_end_date = qdate.toPython()
                self._process_vacation_selection()
        else:
            # Selección simple
            self.selected_start_date = qdate.toPython()
            self.selected_end_date = qdate.toPython()
            self._process_vacation_selection()
    
    def show_day_information(self, selected_date):
        """Muestra información detallada de un día específico"""
        # Obtener todas las vacaciones para esta fecha
        vacations = self.vacation_manager.get_vacations_for_date(selected_date)
        
        if not vacations:
            QMessageBox.information(self, "📅 Información del Día", 
                                  f"No hay vacaciones programadas para el {selected_date.strftime('%d/%m/%Y')}")
            return
        
        # Crear mensaje con información detallada
        message = f"📅 Vacaciones del {selected_date.strftime('%d/%m/%Y')}\n\n"
        
        for vacation in vacations:
            employee_name = self.vacation_manager.get_employee_name(vacation.employee_id)
            status_emoji = "✅" if vacation.status == "approved" else "⏳" if vacation.status == "pending" else "❌"
            status_text = "Aprobada" if vacation.status == "approved" else "Pendiente" if vacation.status == "pending" else "Cancelada"
            
            message += f"{status_emoji} <b>{employee_name}</b>\n"
            message += f"   Estado: {status_text}\n"
            message += f"   Período: {vacation.start_date.strftime('%d/%m/%Y')} - {vacation.end_date.strftime('%d/%m/%Y')}\n"
            message += f"   Días: {vacation.days_count}\n\n"
        
        QMessageBox.information(self, "📅 Información del Día", message)
    
    def on_calendar_double_clicked(self, qdate):
        """Maneja el doble clic en una fecha del calendario"""
        # Si no hay empleado seleccionado, mostrar información del día
        if not self.current_employee:
            self.show_day_information(qdate.toPython())
            return
        
        # Confirmar selección con doble clic
        self.selected_start_date = qdate.toPython()
        self.selected_end_date = qdate.toPython()
        self._process_vacation_selection()
    
    def _process_vacation_selection(self):
        """Procesa la selección de fechas para crear vacaciones"""
        if not self.selected_start_date or not self.selected_end_date:
            return
        
        # Asegurar que la fecha de inicio sea anterior a la de fin
        if self.selected_start_date > self.selected_end_date:
            self.selected_start_date, self.selected_end_date = self.selected_end_date, self.selected_start_date
        
        # Calcular días de vacaciones
        days_count = self.vacation_manager.calculate_working_days(self.selected_start_date, self.selected_end_date)
        
        # Mostrar información de selección sin verificar conflictos
        self._highlight_selected_dates()
        self.vacation_info_label.setText(
            f"📅 Rango seleccionado: {self.selected_start_date.strftime('%d/%m/%Y')} - {self.selected_end_date.strftime('%d/%m/%Y')}\n\n"
            f"👤 Empleado: {self.current_employee.name}\n"
            f"📊 Días de vacaciones: {days_count}\n\n"
            f"Haz clic en '✅ Crear' para crear la vacación"
        )
    
    def _highlight_selected_dates(self):
        """Resalta visualmente las fechas seleccionadas con un color azul claro muy visible"""
        if not self.selected_start_date or not self.selected_end_date:
            return
        
        print(f"🎯 Resaltando fechas seleccionadas: {self.selected_start_date} - {self.selected_end_date}")
        
        # Aplicar resaltado a todas las fechas en el rango
        current_date = self.selected_start_date
        highlighted_count = 0
        
        while current_date <= self.selected_end_date:
            qdate = QDate(current_date.year, current_date.month, current_date.day)
            
            # Obtener el formato actual de la fecha
            current_format = self.calendar.dateTextFormat(qdate)
            
            # Crear un nuevo formato para la selección
            highlight_format = QTextCharFormat()
            
            # Si la fecha ya tiene un color de vacación, aplicar un overlay azul claro
            if current_format.background().style() != Qt.BrushStyle.NoBrush:
                # La fecha ya tiene un color de vacación, aplicar un overlay azul claro
                background_color = current_format.background().color()
                
                # Crear un color azul claro semi-transparente para el overlay
                blue_overlay = QColor(135, 206, 250, 180)  # Azul claro con transparencia
                
                # Combinar el color original con el overlay azul
                combined_color = QColor(
                    min(255, (background_color.red() + blue_overlay.red()) // 2),
                    min(255, (background_color.green() + blue_overlay.green()) // 2),
                    min(255, (background_color.blue() + blue_overlay.blue()) // 2)
                )
                
                highlight_format.setBackground(combined_color)
                
                # Usar texto negro para mejor contraste con el azul claro
                highlight_format.setForeground(QColor(0, 0, 0))
                highlight_format.setFontWeight(QFont.Weight.Bold)
            else:
                # No hay color de vacación, aplicar azul claro sólido muy visible
                highlight_format.setBackground(QColor(135, 206, 250))  # Azul claro muy visible
                highlight_format.setForeground(QColor(0, 0, 0))  # Negro para contraste
                highlight_format.setFontWeight(QFont.Weight.Bold)
            
            self.calendar.setDateTextFormat(qdate, highlight_format)
            highlighted_count += 1
            current_date += timedelta(days=1)
        
        print(f"✅ Resaltadas {highlighted_count} fechas en el rango seleccionado con azul claro")
        
        # Forzar actualización visual del calendario
        self.calendar.update()
    
    def check_vacation_conflicts(self, start_date, end_date):
        """Verifica conflictos de vacaciones para el empleado seleccionado"""
        if not self.current_employee:
            return False, "No hay empleado seleccionado"
        
        # Verificar conflictos del empleado
        no_conflicts, conflict_message = self.vacation_manager.check_vacation_conflicts(
            self.current_employee.id, start_date, end_date
        )
        
        if not no_conflicts:
            return True, conflict_message
        
        # Verificar conflictos a nivel de empresa
        no_company_conflicts, company_message, conflicting_employees = self.vacation_manager.check_company_wide_conflicts(
            start_date, end_date, self.current_employee.id
        )
        
        if not no_company_conflicts:
            return True, company_message
        
        return False, "No hay conflictos"
    
    def validate_vacation_request(self):
        """Valida la solicitud de vacaciones"""
        if not self.current_employee:
            return False, "Debe seleccionar un empleado"
        
        if not self.selected_start_date or not self.selected_end_date:
            return False, "Debe seleccionar un rango de fechas"
        
        if self.selected_start_date > self.selected_end_date:
            return False, "La fecha de inicio debe ser anterior a la fecha de fin"
        
        if self.selected_start_date < date.today():
            return False, "No se pueden solicitar vacaciones en fechas pasadas"
        
        # Verificar elegibilidad del empleado
        is_eligible, eligibility_message = self.vacation_manager.check_employee_eligibility(self.current_employee)
        if not is_eligible:
            return False, eligibility_message
        
        return True, "Solicitud válida"
    
    def create_vacation(self):
        """Crea una nueva vacación"""
        # Validar la solicitud
        is_valid, message = self.validate_vacation_request()
        if not is_valid:
            QMessageBox.warning(self, "⚠️ Error de Validación", message)
            return
        
        # Calcular días de vacaciones
        days_count = self.vacation_manager.calculate_working_days(self.selected_start_date, self.selected_end_date)
        
        # Verificar conflictos
        has_conflicts, conflict_message = self.check_vacation_conflicts(self.selected_start_date, self.selected_end_date)
        
        if has_conflicts:
            # Mostrar advertencia específica de conflicto
            warning_message = f"⚠️ CONFLICTO DE VACACIONES\n\n"
            warning_message += f"La vacación que intentas crear coincide con:\n\n"
            warning_message += f"{conflict_message}\n\n"
            warning_message += f"¿Estás seguro de que quieres crear esta vacación?"
            
            reply = QMessageBox.question(
                self,
                "⚠️ Conflicto de Vacaciones",
                warning_message,
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Usar el método que permite conflictos
                success, message, vacation = self.vacation_manager.create_vacation_with_conflicts(
                    self.current_employee.id, self.selected_start_date, self.selected_end_date
                )
                
                if success:
                    QMessageBox.information(self, "✅ Éxito", f"Vacación creada exitosamente a pesar del conflicto.\n\n{message}")
                    self.vacation_created.emit()
                    self.clear_selection()
                    self.refresh_calendar()
                else:
                    QMessageBox.warning(self, "❌ Error", message)
            else:
                # Usuario canceló la creación
                QMessageBox.information(self, "ℹ️ Cancelado", "Creación de vacación cancelada por el usuario.")
        else:
            # No hay conflictos, crear normalmente
            success, message, vacation = self.vacation_manager.create_vacation(
                self.current_employee.id, self.selected_start_date, self.selected_end_date
            )
            
            if success:
                QMessageBox.information(self, "✅ Éxito", message)
                self.vacation_created.emit()
                self.clear_selection()
                self.refresh_calendar()
            else:
                QMessageBox.warning(self, "❌ Error", message)
    
    def clear_selection(self):
        """Limpia la selección actual"""
        self.selected_start_date = None
        self.selected_end_date = None
        
        # Limpiar el resaltado visual del calendario
        self.refresh_calendar()
        
        # Limpiar información de vacaciones
        if self.current_employee:
            self.update_employee_info()
        else:
            self.vacation_info_label.setText("")
    
    def update_employee_info(self):
        """Actualiza la información mostrada del empleado"""
        if not self.current_employee:
            self.employee_name_label.setText("👤 Seleccione un empleado")
            self.vacation_info_label.setText("")
            self.create_vacation_btn.setEnabled(False)
            return
        
        # Obtener resumen de vacaciones
        summary = self.vacation_manager.get_employee_vacation_summary(self.current_employee.id)
        
        if summary:
            employee = summary['employee']
            self.employee_name_label.setText(f"👤 {employee.name} - {employee.position}")
            
            # Información ultra-compacta SOLO con días disponibles
            days_available = summary['days_available']
            is_eligible = summary['is_eligible']
            
            # Color del estado de elegibilidad
            eligibility_color = "#28a745" if is_eligible else "#dc3545"
            eligibility_text = "✅ Elegible" if is_eligible else "❌ No elegible"
            
            # Formato ultra-compacto SOLO con días disponibles
            info_text = f"""
            <div style="font-size: 10px; line-height: 1.0; margin: 0; padding: 0;">
                <div style="margin-bottom: 2px;"><b>📊 Días Disponibles: <span style="color: #007bff; font-size: 14px; font-weight: bold;">{days_available}</span></b></div>
                <div style="color: {eligibility_color}; font-weight: bold;">{eligibility_text}</div>
            </div>
            """
            
            self.vacation_info_label.setText(info_text)
            self.create_vacation_btn.setEnabled(is_eligible and days_available > 0)
        else:
            self.employee_name_label.setText(f"👤 {self.current_employee.name} - {self.current_employee.position}")
            self.vacation_info_label.setText("No se pudo cargar la información de vacaciones")
            self.create_vacation_btn.setEnabled(False)
    
    def on_employee_selected(self, employee_name):
        """Maneja la selección de un empleado en el autocompletador"""
        self.employee_combo.setText(employee_name)
        self.on_employee_changed()
