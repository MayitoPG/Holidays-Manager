from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                QComboBox, QDateEdit, QMessageBox, QFrame, QLineEdit, 
                                QCompleter, QDialogButtonBox, QFormLayout)
from PySide6.QtCore import Qt, QDate, QStringListModel
from PySide6.QtGui import QColor
from datetime import date
from typing import Dict, List, Tuple, Optional
from models.employee import Employee, Vacation
from backend.vacation_logic import VacationManager
from ui.custom_calendar_widget import CustomCalendarWidget


class VacationDialog(QDialog):
    """Diálogo para crear/editar vacaciones con coherencia visual"""
    
    def __init__(self, parent=None, vacation_manager=None, vacation=None):
        super().__init__(parent)
        self.vacation_manager = vacation_manager
        self.vacation = vacation
        self.employee_id = None
        self.start_date = None
        self.end_date = None
        self.status = "pending"
        
        self.setWindowTitle("➕ Nueva Vacación" if not vacation else "✏️ Editar Vacación")
        self.setModal(True)
        self.resize(500, 400)
        self.setup_ui()
        self.load_employees()
        
        if vacation:
            self.load_vacation_data()
        
        # Cargar datos de vacaciones para el calendario personalizado
        self.load_vacation_data_for_calendar()
    
    def setup_ui(self):
        """Configura la interfaz de usuario con coherencia visual"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Panel principal con estilo coherente
        main_panel = QFrame()
        main_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #dee2e6;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        panel_layout = QVBoxLayout(main_panel)
        panel_layout.setSpacing(15)
        
        # Título del diálogo
        title_label = QLabel("🏖️ Gestión de Vacaciones")
        title_label.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #495057;
            margin-bottom: 10px;
            text-align: center;
        """)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(title_label)
        
        # Formulario con estilo coherente
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Estilo para las etiquetas
        label_style = """
            font-size: 12px;
            font-weight: bold;
            color: #495057;
            min-width: 120px;
        """
        
        # Campo de empleado con autocompletado
        employee_label = QLabel("👤 Empleado:")
        employee_label.setStyleSheet(label_style)
        
        self.employee_combo = QLineEdit()
        self.employee_combo.setPlaceholderText("Buscar empleado...")
        self.employee_combo.setMinimumHeight(35)
        self.employee_combo.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #e9ecef;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
                color: #495057;
                min-height: 20px;
            }
            QLineEdit:hover {
                border-color: #007bff;
            }
            QLineEdit:focus {
                border-color: #007bff;
                outline: none;
            }
        """)
        
        # Crear autocompletador
        self.employee_completer = QCompleter()
        self.employee_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.employee_completer.setFilterMode(Qt.MatchFlag.MatchContains)
        self.employee_completer.setMaxVisibleItems(10)
        
        # Estilo para el popup del autocompletador
        self.employee_completer.popup().setStyleSheet("""
            QAbstractItemView {
                background-color: white;
                border: 1px solid #ced4da;
                border-radius: 4px;
                color: #495057;
                font-size: 11px;
                padding: 4px;
                selection-background-color: #007bff;
                selection-color: white;
            }
            QAbstractItemView::item {
                padding: 8px;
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
        self.employee_combo.textChanged.connect(self.on_employee_changed)
        self.employee_completer.activated.connect(self.on_employee_selected)
        
        form_layout.addRow(employee_label, self.employee_combo)
        
        # Fecha de inicio
        start_label = QLabel("📅 Fecha Inicio:")
        start_label.setStyleSheet(label_style)
        self.start_date_edit = QDateEdit()
        
        # Usar calendario personalizado
        custom_calendar = CustomCalendarWidget()
        self.start_date_edit.setCalendarWidget(custom_calendar)
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(QDate.currentDate())
        self.start_date_edit.setMinimumHeight(35)
        self.start_date_edit.setStyleSheet("""
            QDateEdit {
                padding: 8px 12px;
                border: 2px solid #e9ecef;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
                color: #495057;
                min-height: 20px;
            }
            QDateEdit:hover {
                border-color: #007bff;
            }
            QDateEdit:focus {
                border-color: #007bff;
                outline: none;
            }
            QDateEdit::drop-down {
                border: none;
                width: 20px;
            }
            QDateEdit::down-arrow {
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid #6c757d;
                margin-right: 8px;
            }
            QCalendarWidget {
                background-color: white;
                border: 2px solid #ced4da;
                border-radius: 8px;
                font-size: 11px;
                padding: 8px;
                min-width: 280px;
                min-height: 200px;
            }
            QCalendarWidget QToolButton {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                color: #495057;
                min-width: 25px;
                min-height: 25px;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #e9ecef;
            }
            QCalendarWidget QMenu {
                background-color: white;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 11px;
                padding: 4px;
            }
            QCalendarWidget QAbstractItemView {
                background-color: white;
                selection-background-color: #007bff;
                selection-color: white;
                alternate-background-color: #f8f9fa;
                font-size: 11px;
                padding: 2px;
            }
            QCalendarWidget QAbstractItemView:item {
                padding: 4px;
                border-radius: 3px;
            }
            QCalendarWidget QAbstractItemView:item:hover {
                background-color: #e3f2fd;
            }
            QCalendarWidget QAbstractItemView:item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
        form_layout.addRow(start_label, self.start_date_edit)
        
        # Fecha de fin
        end_label = QLabel("📅 Fecha Fin:")
        end_label.setStyleSheet(label_style)
        self.end_date_edit = QDateEdit()
        
        # Usar calendario personalizado
        custom_calendar_end = CustomCalendarWidget()
        self.end_date_edit.setCalendarWidget(custom_calendar_end)
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setMinimumHeight(35)
        self.end_date_edit.setStyleSheet("""
            QDateEdit {
                padding: 8px 12px;
                border: 2px solid #e9ecef;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
                color: #495057;
                min-height: 20px;
            }
            QDateEdit:hover {
                border-color: #007bff;
            }
            QDateEdit:focus {
                border-color: #007bff;
                outline: none;
            }
            QDateEdit::drop-down {
                border: none;
                width: 20px;
            }
            QDateEdit::down-arrow {
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid #6c757d;
                margin-right: 8px;
            }
            QCalendarWidget {
                background-color: white;
                border: 2px solid #ced4da;
                border-radius: 8px;
                font-size: 11px;
                padding: 8px;
                min-width: 280px;
                min-height: 200px;
            }
            QCalendarWidget QToolButton {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                padding: 6px;
                font-size: 11px;
                color: #495057;
                min-width: 25px;
                min-height: 25px;
            }
            QCalendarWidget QToolButton:hover {
                background-color: #e9ecef;
            }
            QCalendarWidget QMenu {
                background-color: white;
                border: 1px solid #ced4da;
                border-radius: 4px;
                font-size: 11px;
                padding: 4px;
            }
            QCalendarWidget QAbstractItemView {
                background-color: white;
                selection-background-color: #007bff;
                selection-color: white;
                alternate-background-color: #f8f9fa;
                font-size: 11px;
                padding: 2px;
            }
            QCalendarWidget QAbstractItemView:item {
                padding: 4px;
                border-radius: 3px;
            }
            QCalendarWidget QAbstractItemView:item:hover {
                background-color: #e3f2fd;
            }
            QCalendarWidget QAbstractItemView:item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
        form_layout.addRow(end_label, self.end_date_edit)
        
        # Estado
        status_label = QLabel("🔄 Estado:")
        status_label.setStyleSheet(label_style)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["pending", "approved", "cancelled"])
        self.status_combo.setMinimumHeight(35)
        self.status_combo.setStyleSheet("""
            QComboBox {
                padding: 8px 12px;
                border: 2px solid #e9ecef;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
                color: #495057;
                min-height: 20px;
            }
            QComboBox:hover {
                border-color: #007bff;
            }
            QComboBox:focus {
                border-color: #007bff;
                outline: none;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid #6c757d;
                margin-right: 8px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                border: 1px solid #ced4da;
                border-radius: 4px;
                selection-background-color: #007bff;
                selection-color: white;
                color: #495057;
                font-size: 11px;
                padding: 4px;
            }
            QComboBox QAbstractItemView::item {
                padding: 8px;
                border-radius: 2px;
            }
            QComboBox QAbstractItemView::item:hover {
                background-color: #e9ecef;
                color: #495057;
            }
            QComboBox QAbstractItemView::item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
        form_layout.addRow(status_label, self.status_combo)
        
        panel_layout.addLayout(form_layout)
        
        # Información del empleado con diseño mejorado
        self.employee_info_label = QLabel()
        self.employee_info_label.setWordWrap(True)
        self.employee_info_label.setMinimumHeight(100)
        self.employee_info_label.setStyleSheet("""
            QLabel {
                padding: 15px;
                background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
                border: 2px solid #dee2e6;
                border-radius: 8px;
                font-size: 11px;
                color: #495057;
                line-height: 1.4;
            }
        """)
        self.employee_info_label.setText("👤 Seleccione un empleado para ver su información de vacaciones")
        panel_layout.addWidget(self.employee_info_label)
        
        layout.addWidget(main_panel)
        
        # Botones con estilo mejorado
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.validate_and_accept)
        button_box.rejected.connect(self.reject)
        
        # Estilo para los botones
        button_box.setStyleSheet("""
            QDialogButtonBox QPushButton {
                padding: 8px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
                min-width: 80px;
                min-height: 30px;
            }
            QDialogButtonBox QPushButton[text="OK"] {
                background-color: #28a745;
                color: white;
                border: none;
            }
            QDialogButtonBox QPushButton[text="OK"]:hover {
                background-color: #218838;
            }
            QDialogButtonBox QPushButton[text="Cancel"] {
                background-color: #6c757d;
                color: white;
                border: none;
            }
            QDialogButtonBox QPushButton[text="Cancel"]:hover {
                background-color: #5a6268;
            }
        """)
        
        layout.addWidget(button_box)
        self.setLayout(layout)
    
    def load_employees(self):
        """Carga la lista de empleados en el autocompletador"""
        employees = self.vacation_manager.db_manager.get_all_employees()
        employee_names = [f"{employee.name} - {employee.position}" for employee in employees]
        
        # Crear modelo para el autocompletador
        model = QStringListModel(employee_names)
        self.employee_completer.setModel(model)
        
        # Guardar referencia a los empleados
        self.employees = employees
    
    def on_employee_changed(self):
        """Maneja el cambio de texto en el campo de empleado"""
        employee_text = self.employee_combo.text()
        if employee_text:
            # Buscar el empleado por nombre
            for employee in self.employees:
                if f"{employee.name} - {employee.position}" == employee_text:
                    self.employee_id = employee.id
                    self.update_employee_info(employee)
                    return
            
            # Si no se encuentra, limpiar
            self.employee_id = None
            self.employee_info_label.setText("👤 Empleado no encontrado")
        else:
            self.employee_id = None
            self.employee_info_label.setText("👤 Seleccione un empleado para ver su información de vacaciones")
    
    def on_employee_selected(self, employee_name):
        """Maneja la selección de un empleado en el autocompletador"""
        self.employee_combo.setText(employee_name)
        self.on_employee_changed()
    
    def update_employee_info(self, employee):
        """Actualiza la información mostrada del empleado"""
        # Obtener resumen de vacaciones
        summary = self.vacation_manager.get_employee_vacation_summary(employee.id)
        
        if summary:
            # Solo mostrar días disponibles
            info_text = f"📊 Información de Vacaciones - {employee.name}\n\n"
            info_text += f"🎯 Días disponibles: {summary['days_available']}\n"
            
            if summary['is_eligible']:
                info_text += "✅ Elegible para vacaciones"
            else:
                info_text += "❌ No elegible para vacaciones"
            
            self.employee_info_label.setText(info_text)
        else:
            self.employee_info_label.setText(f"👤 {employee.name} - {employee.position}\n\nNo se pudo cargar la información de vacaciones")
    
    def validate_and_accept(self):
        """Valida los datos antes de aceptar"""
        if not self.employee_id:
            QMessageBox.warning(self, "⚠️ Error", "Por favor, seleccione un empleado.")
            return
        
        start_date = self.start_date_edit.date().toPython()
        end_date = self.end_date_edit.date().toPython()
        
        if start_date > end_date:
            QMessageBox.warning(self, "⚠️ Error", "La fecha de inicio no puede ser posterior a la fecha de fin.")
            return
        
        # Guardar los datos
        self.start_date = start_date
        self.end_date = end_date
        self.status = self.status_combo.currentText()
        
        self.accept()
    
    def load_vacation_data(self):
        """Carga los datos de la vacación para editar"""
        if not self.vacation:
            return
        
        # Buscar el empleado
        for employee in self.employees:
            if employee.id == self.vacation.employee_id:
                employee_text = f"{employee.name} - {employee.position}"
                self.employee_combo.setText(employee_text)
                self.employee_id = employee.id
                self.update_employee_info(employee)
                break
        
        # Cargar fechas
        self.start_date_edit.setDate(QDate(self.vacation.start_date.year, self.vacation.start_date.month, self.vacation.start_date.day))
        self.end_date_edit.setDate(QDate(self.vacation.end_date.year, self.vacation.end_date.month, self.vacation.end_date.day))
        
        # Cargar estado
        self.status_combo.setCurrentText(self.vacation.status) 
    
    def load_vacation_data_for_calendar(self):
        """Carga los datos de vacaciones para mostrar en el calendario personalizado"""
        if not self.vacation_manager:
            return
        
        # Obtener todas las vacaciones aprobadas
        all_vacations = self.vacation_manager.db_manager.get_all_vacations()
        vacation_data = {}
        
        for vacation in all_vacations:
            if vacation.status == "approved":
                # Obtener el nombre del empleado
                employee = self.vacation_manager.db_manager.get_employee_by_id(vacation.employee_id)
                if employee:
                    employee_name = employee.name
                    
                    # Agregar cada día de la vacación al diccionario
                    current_date = vacation.start_date
                    while current_date <= vacation.end_date:
                        if current_date not in vacation_data:
                            vacation_data[current_date] = []
                        vacation_data[current_date].append((employee_name, vacation.status))
                        current_date = date(current_date.year, current_date.month, current_date.day + 1)
        
        # Configurar los calendarios personalizados
        if hasattr(self, 'start_date_edit'):
            calendar = self.start_date_edit.calendarWidget()
            if isinstance(calendar, CustomCalendarWidget):
                calendar.set_vacation_data(vacation_data)
                calendar.update()  # Forzar actualización
        
        if hasattr(self, 'end_date_edit'):
            calendar = self.end_date_edit.calendarWidget()
            if isinstance(calendar, CustomCalendarWidget):
                calendar.set_vacation_data(vacation_data)
                calendar.update()  # Forzar actualización 