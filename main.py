import sys
from datetime import date
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QTabWidget, QPushButton, QLabel, 
                               QLineEdit, QDateEdit, QMessageBox, QTableWidget,
                               QTableWidgetItem, QHeaderView, QFrame, QFormLayout,
                               QSpinBox, QDialog, QDialogButtonBox, QSizePolicy)
from PySide6.QtCore import Qt, QDate, Signal, QTimer
from PySide6.QtGui import QFont, QIcon, QColor

from backend.db_access import DatabaseManager
from backend.vacation_logic import VacationManager
from models.employee import Employee
from ui.calendar_view import VacationCalendarWidget, VacationListView


class EmployeeDialog(QDialog):
    """Diálogo para agregar/editar empleados"""
    
    def __init__(self, parent=None, employee=None):
        super().__init__(parent)
        self.employee = employee
        self.setup_ui()
        if employee:
            self.load_employee_data()
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        self.setWindowTitle("Empleado" if self.employee else "Nuevo Empleado")
        self.setModal(True)
        self.setFixedSize(500, 450)
        
        # Estilo principal del diálogo
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
                color: #212529;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título con icono
        title_layout = QHBoxLayout()
        title_icon = QLabel("👤")
        title_icon.setStyleSheet("font-size: 24px; margin-right: 10px;")
        title_layout.addWidget(title_icon)
        
        title = QLabel("Crear Nuevo Empleado" if not self.employee else "Editar Empleado")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("""
            color: #2c3e50;
            margin-bottom: 15px;
            padding: 5px;
        """)
        title_layout.addWidget(title)
        title_layout.addStretch()
        layout.addLayout(title_layout)
        
        # Panel principal con fondo blanco
        main_panel = QLabel()
        main_panel.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        main_panel.setMinimumHeight(300)
        
        panel_layout = QVBoxLayout(main_panel)
        panel_layout.setSpacing(12)
        
        # Formulario con estilos mejorados
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Estilo común para labels
        label_style = """
            QLabel {
                color: #495057;
                font-weight: bold;
                font-size: 12px;
                padding: 5px;
            }
        """
        
        # Campo de nombre
        name_label = QLabel("👤 Nombre:")
        name_label.setStyleSheet(label_style)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Ingrese el nombre completo")
        self.name_edit.setMinimumHeight(35)
        self.name_edit.setStyleSheet("""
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
        form_layout.addRow(name_label, self.name_edit)
        
        # Campo de cargo
        position_label = QLabel("💼 Cargo:")
        position_label.setStyleSheet(label_style)
        self.position_edit = QLineEdit()
        self.position_edit.setPlaceholderText("Ingrese el cargo")
        self.position_edit.setMinimumHeight(35)
        self.position_edit.setStyleSheet("""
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
        form_layout.addRow(position_label, self.position_edit)
        
        # Campo de iniciales
        initials_label = QLabel("🏷️ Iniciales:")
        initials_label.setStyleSheet(label_style)
        self.initials_edit = QLineEdit()
        self.initials_edit.setPlaceholderText("Ej: JP (opcional)")
        self.initials_edit.setMaxLength(5)
        self.initials_edit.setMinimumHeight(35)
        self.initials_edit.setStyleSheet("""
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
        form_layout.addRow(initials_label, self.initials_edit)
        
        # Fecha de inicio
        start_label = QLabel("📅 Fecha Inicio:")
        start_label.setStyleSheet(label_style)
        self.start_date_edit = QDateEdit()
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
                width: 25px;
            }
            QDateEdit::down-arrow {
                image: none;
                border-left: 6px solid transparent;
                border-right: 6px solid transparent;
                border-top: 6px solid #6c757d;
                margin-right: 8px;
            }
        """)
        form_layout.addRow(start_label, self.start_date_edit)
        
        # Campo para días de vacaciones totales
        vacation_label = QLabel("🏖️ Días de Vacaciones:")
        vacation_label.setStyleSheet(label_style)
        self.vacation_days_edit = QSpinBox()
        self.vacation_days_edit.setMinimum(0)
        self.vacation_days_edit.setMaximum(365)
        self.vacation_days_edit.setSuffix(" días")
        self.vacation_days_edit.setMinimumHeight(35)
        self.vacation_days_edit.setStyleSheet("""
            QSpinBox {
                padding: 8px 12px;
                border: 2px solid #e9ecef;
                border-radius: 6px;
                background-color: white;
                font-size: 12px;
                color: #495057;
                min-height: 20px;
            }
            QSpinBox:hover {
                border-color: #007bff;
            }
            QSpinBox:focus {
                border-color: #007bff;
                outline: none;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                border: none;
                background-color: #f8f9fa;
                border-radius: 3px;
                margin: 2px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #e9ecef;
            }
        """)
        form_layout.addRow(vacation_label, self.vacation_days_edit)
        
        # Campo de último aniversario (solo lectura cuando se edita)
        if self.employee:  # Solo mostrar cuando se está editando
            anniversary_label = QLabel("🎂 Último Aniversario:")
            anniversary_label.setStyleSheet(label_style)
            self.anniversary_edit = QLineEdit()
            self.anniversary_edit.setReadOnly(True)
            self.anniversary_edit.setPlaceholderText("Se calcula automáticamente")
            self.anniversary_edit.setMinimumHeight(35)
            self.anniversary_edit.setStyleSheet("""
                QLineEdit {
                    padding: 8px 12px;
                    border: 2px solid #e9ecef;
                    border-radius: 6px;
                    background-color: #f8f9fa;
                    font-size: 12px;
                    color: #6c757d;
                    min-height: 20px;
                }
            """)
            form_layout.addRow(anniversary_label, self.anniversary_edit)
        
        panel_layout.addLayout(form_layout)
        
        # Información de cálculo con diseño mejorado
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setMinimumHeight(80)
        self.info_label.setStyleSheet("""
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
        panel_layout.addWidget(self.info_label)
        
        layout.addWidget(main_panel)
        
        # Botones con estilo mejorado
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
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
        
        # Conectar el cambio de fecha para recalcular días automáticamente
        self.start_date_edit.dateChanged.connect(self.calculate_vacation_days)
        self.calculate_vacation_days()
        
        # Calcular días iniciales
        self.calculate_vacation_days()
    
    def calculate_vacation_days(self):
        """Calcula automáticamente los días de vacaciones basándose en la fecha de inicio"""
        start_date = self.start_date_edit.date().toPython()
        current_date = date.today()
        
        # Calcular años completos trabajados hasta la fecha actual
        years_worked = (current_date - start_date).days / 365.25
        complete_years = int(years_worked)  # Solo años completos
        
        # Calcular días de vacaciones (15 días por año completo)
        calculated_days = complete_years * 15
        
        # Asegurar que no sea negativo
        calculated_days = max(0, calculated_days)
        
        # Calcular el último aniversario procesado
        # Si la fecha de inicio es anterior al año actual, usar el aniversario del año actual
        if start_date.year < current_date.year:
            # Calcular el aniversario del año actual (mismo mes y día)
            current_anniversary = start_date.replace(year=current_date.year)
            
            # Si el aniversario del año actual ya pasó, usarlo como último aniversario
            # Si aún no ha pasado, usar el aniversario del año anterior
            if current_anniversary <= current_date:
                last_anniversary = current_anniversary
            else:
                last_anniversary = start_date.replace(year=current_date.year - 1)
        else:
            # Si la fecha de inicio es del año actual, usar la fecha de inicio
            last_anniversary = start_date
        
        # Actualizar el campo (sin disparar la señal para evitar recursión)
        self.vacation_days_edit.blockSignals(True)
        self.vacation_days_edit.setValue(calculated_days)
        self.vacation_days_edit.blockSignals(False)
        
        # Mostrar información adicional con lógica clara
        if complete_years == 0:
            info_text = f"ℹ️ Años trabajados: {years_worked:.1f} | Días calculados: 0 (se requieren años completos)"
        elif complete_years == 1:
            info_text = f"ℹ️ Años trabajados: {complete_years} año completo | Días calculados: {calculated_days} (15 por año)"
        else:
            info_text = f"ℹ️ Años trabajados: {complete_years} años completos | Días calculados: {calculated_days} (15 por año)"
        
        # Agregar información sobre el último aniversario
        info_text += f"\n📅 Último aniversario: {last_anniversary.strftime('%d/%m/%Y')}"
        
        self.info_label.setText(info_text)
        
        # Guardar el último aniversario para usarlo en get_employee_data
        self.calculated_last_anniversary = last_anniversary
    
    def load_employee_data(self):
        """Carga los datos del empleado en el formulario"""
        if self.employee:
            self.name_edit.setText(self.employee.name)
            self.position_edit.setText(self.employee.position)
            # Convertir iniciales a cadena para evitar errores
            initials = str(self.employee.initials) if self.employee.initials else ""
            self.initials_edit.setText(initials)
            self.start_date_edit.setDate(QDate(self.employee.start_date))
            self.vacation_days_edit.setValue(self.employee.vacation_days_available)
            
            # Cargar fecha de último aniversario si existe
            if hasattr(self, 'anniversary_edit') and self.employee.last_anniversary_processed:
                anniversary_text = self.employee.last_anniversary_processed.strftime("%d/%m/%Y")
                self.anniversary_edit.setText(anniversary_text)
            elif hasattr(self, 'anniversary_edit'):
                self.anniversary_edit.setText("N/A")
            
            # NO recalcular días cuando se edita - mostrar información actual
            if hasattr(self, 'info_label'):
                self.info_label.setText(f"ℹ️ Días actuales: {self.employee.vacation_days_available} días disponibles")
        else:
            # Solo recalcular cuando se crea un nuevo empleado
            self.calculate_vacation_days()
    
    def get_employee_data(self) -> Employee:
        """Obtiene los datos del formulario como objeto Employee"""
        # Validar iniciales si se proporcionaron
        initials = self.initials_edit.text().strip()
        if initials:
            # Verificar que las iniciales sean únicas
            if not self.parent().db_manager.check_initials_unique(initials, self.employee.id if self.employee else None):
                raise ValueError(f"Las iniciales '{initials}' ya están en uso por otro empleado")
        
        start_date = self.start_date_edit.date().toPython()
        
        # Si es un nuevo empleado, usar el último aniversario calculado
        # Si es edición, mantener el valor existente
        if self.employee:
            # Edición: mantener el último aniversario existente
            last_anniversary = self.employee.last_anniversary_processed
        else:
            # Nuevo empleado: usar el último aniversario calculado
            last_anniversary = getattr(self, 'calculated_last_anniversary', start_date)
        
        return Employee(
            id=self.employee.id if self.employee else None,
            name=self.name_edit.text(),
            position=self.position_edit.text(),
            initials=initials if initials else None,
            start_date=start_date,
            vacation_days_available=self.vacation_days_edit.value(),
            last_anniversary_processed=last_anniversary
        )


class EmployeeManagementWidget(QWidget):
    """Widget para gestionar empleados"""
    
    employee_added = Signal()  # Señal emitida cuando se agrega un empleado
    
    def __init__(self, db_manager: DatabaseManager):
        super().__init__()
        self.db_manager = db_manager
        self.setup_ui()
        self.refresh_employees()
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)
        
        # Panel superior con título y botones (similar a la lista de vacaciones)
        top_panel = QHBoxLayout()
        
        # Título de la lista
        title_label = QLabel("👥 Gestión de Empleados")
        title_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #495057; 
            margin-right: 15px;
        """)
        top_panel.addWidget(title_label)
        
        # Espaciador para empujar botones a la derecha
        top_panel.addStretch()
        
        # Botón para añadir nuevo empleado
        self.add_employee_btn = QPushButton("➕ Nuevo Empleado")
        self.add_employee_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
        """)
        top_panel.addWidget(self.add_employee_btn)
        
        # Botón para editar empleado seleccionado
        self.edit_employee_btn = QPushButton("✏️ Editar")
        self.edit_employee_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: #212529;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e0a800;
            }
            QPushButton:pressed {
                background-color: #d39e00;
            }
            QPushButton:disabled {
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)
        self.edit_employee_btn.setEnabled(False)
        top_panel.addWidget(self.edit_employee_btn)
        
        # Botón para eliminar empleado seleccionado
        self.delete_employee_btn = QPushButton("🗑️ Eliminar")
        self.delete_employee_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
            QPushButton:pressed {
                background-color: #bd2130;
            }
            QPushButton:disabled {
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)
        self.delete_employee_btn.setEnabled(False)
        top_panel.addWidget(self.delete_employee_btn)
        
        layout.addLayout(top_panel)
        
        # Tabla de empleados con política de expansión (mismo estilo que vacaciones)
        self.employee_table = QTableWidget()
        self.employee_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.employee_table.setColumnCount(7)
        self.employee_table.setHorizontalHeaderLabels([
            "ID", "Nombre", "Cargo", "Iniciales", "Fecha Inicio", "Días Disponibles", "Último Aniversario"
        ])
        
        # Configurar tabla con mejor distribución
        header = self.employee_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Nombre estirable
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Cargo estirable
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Iniciales
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Fecha
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)  # Días disponibles
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # Último aniversario
        
        # Configurar selección
        self.employee_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.employee_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # Estilo para la tabla (mismo que vacaciones)
        self.employee_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                gridline-color: #e9ecef;
                alternate-background-color: #f8f9fa;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f8f9fa;
            }
            QTableWidget::item:selected {
                background-color: #007bff;
                color: white;
            }
            QHeaderView::section {
                background-color: #f8f9fa;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #dee2e6;
                font-weight: bold;
                color: #495057;
                font-size: 12px;
            }
        """)
        
        # Habilitar filas alternadas
        self.employee_table.setAlternatingRowColors(True)
        
        layout.addWidget(self.employee_table)
        
        # Conectar señales
        self.add_employee_btn.clicked.connect(self.add_employee)
        self.edit_employee_btn.clicked.connect(self.edit_employee)
        self.delete_employee_btn.clicked.connect(self.delete_employee)
        self.employee_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        self.setLayout(layout)
    
    def on_selection_changed(self):
        """Habilita o deshabilita botones según la selección"""
        has_selection = len(self.employee_table.selectedItems()) > 0
        self.edit_employee_btn.setEnabled(has_selection)
        self.delete_employee_btn.setEnabled(has_selection)
    
    def refresh_employees(self):
        """Actualiza la lista de empleados"""
        print("🔄 DEBUG: refresh_employees llamado")
        # Verificar si algún empleado cumple años hoy y actualizar automáticamente
        anniversary_employees = self.db_manager.check_and_update_anniversary_employees()
        
        # Mostrar notificación si hay empleados que cumplieron años
        if anniversary_employees:
            message = "🎉 ¡Felicitaciones! Los siguientes empleados cumplieron años y recibieron días de vacaciones:\n\n"
            for emp in anniversary_employees:
                message += f"👤 {emp['name']}: {emp['years_completed']} año(s) completado(s)\n"
                message += f"   Días anteriores: {emp['old_days']} → Nuevos días: {emp['new_days']}\n\n"
            
            QMessageBox.information(self, "🎂 Aniversarios Detectados", message)
        
        # Obtener empleados actualizados (SIN resetear los días)
        employees = self.db_manager.get_all_employees()
        print(f"🔄 DEBUG: Obtenidos {len(employees)} empleados de la base de datos")
        
        # Limpiar tabla antes de agregar datos
        self.employee_table.clearContents()
        self.employee_table.setRowCount(len(employees))
        
        for row, employee in enumerate(employees):
            # Crear items con alineación apropiada
            id_item = QTableWidgetItem(str(employee.id))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            name_item = QTableWidgetItem(employee.name)
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            
            position_item = QTableWidgetItem(employee.position)
            position_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            
            initials_item = QTableWidgetItem(employee.initials if employee.initials else "")
            initials_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            date_item = QTableWidgetItem(employee.start_date.strftime("%d/%m/%Y"))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Obtener días disponibles
            available_days = employee.vacation_days_available
            available_days_item = QTableWidgetItem(str(available_days))
            available_days_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Debug específico para cada empleado
            print(f"   🔍 DEBUG: Empleado {employee.name} (ID: {employee.id}) - Días disponibles: {available_days}")
            
            # Aplicar color según disponibilidad
            if available_days <= 0:
                available_days_item.setBackground(QColor("#ffebee"))  # Rojo claro
                available_days_item.setForeground(QColor("#c62828"))  # Rojo oscuro
            elif available_days <= 5:
                available_days_item.setBackground(QColor("#fff3e0"))  # Naranja claro
                available_days_item.setForeground(QColor("#ef6c00"))  # Naranja oscuro
            else:
                available_days_item.setBackground(QColor("#e8f5e8"))  # Verde claro
                available_days_item.setForeground(QColor("#2e7d32"))  # Verde oscuro
            
            # Agregar fecha de último aniversario
            anniversary_date = employee.last_anniversary_processed
            if anniversary_date:
                anniversary_text = anniversary_date.strftime("%d/%m/%Y")
            else:
                anniversary_text = "N/A"
            
            anniversary_item = QTableWidgetItem(anniversary_text)
            anniversary_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Asignar items a la tabla
            self.employee_table.setItem(row, 0, id_item)
            self.employee_table.setItem(row, 1, name_item)
            self.employee_table.setItem(row, 2, position_item)
            self.employee_table.setItem(row, 3, initials_item)
            self.employee_table.setItem(row, 4, date_item)
            self.employee_table.setItem(row, 5, available_days_item)
            self.employee_table.setItem(row, 6, anniversary_item)
        
        # Ajustar columnas después de cargar datos
        self.employee_table.resizeColumnsToContents()
        
        # Asegurar que las columnas estirables mantengan un ancho mínimo
        if self.employee_table.columnWidth(1) < 150:  # Nombre
            self.employee_table.setColumnWidth(1, 150)
        if self.employee_table.columnWidth(2) < 120:  # Cargo
            self.employee_table.setColumnWidth(2, 120)
        
        print("✅ DEBUG: refresh_employees completado")
    
    def add_employee(self):
        """Agrega un nuevo empleado"""
        dialog = EmployeeDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                employee_data = dialog.get_employee_data()
                
                employee_id = self.db_manager.add_employee(employee_data)
                QMessageBox.information(self, "✅ Éxito", f"Empleado agregado con ID: {employee_id}")
                self.refresh_employees()
                self.employee_added.emit()  # Emitir señal para actualizar calendario
            except ValueError as e:
                QMessageBox.warning(self, "⚠️ Error de Validación", str(e))
            except Exception as e:
                QMessageBox.critical(self, "❌ Error", f"Error al agregar empleado: {str(e)}")
    
    def edit_employee(self):
        """Edita el empleado seleccionado"""
        current_row = self.employee_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "⚠️ Advertencia", "Seleccione un empleado para editar")
            return
        
        employee_id = int(self.employee_table.item(current_row, 0).text())
        employee = self.db_manager.get_employee_by_id(employee_id)
        
        if employee:
            dialog = EmployeeDialog(self, employee)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                try:
                    updated_employee = dialog.get_employee_data()
                    success = self.db_manager.update_employee(updated_employee)
                    if success:
                        QMessageBox.information(self, "✅ Éxito", f"Empleado '{employee.name}' actualizado correctamente")
                        self.refresh_employees()
                        # Emitir señal para actualizar calendario
                        self.employee_added.emit()
                    else:
                        QMessageBox.warning(self, "❌ Error", "No se pudo actualizar el empleado")
                except ValueError as e:
                    QMessageBox.warning(self, "⚠️ Error de Validación", str(e))
                except Exception as e:
                    QMessageBox.critical(self, "❌ Error", f"Error al actualizar empleado: {str(e)}")
        else:
            QMessageBox.warning(self, "❌ Error", "No se pudo cargar los datos del empleado")
    
    def delete_employee(self):
        """Elimina el empleado seleccionado"""
        current_row = self.employee_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "⚠️ Advertencia", "Seleccione un empleado para eliminar")
            return
        
        employee_id = int(self.employee_table.item(current_row, 0).text())
        employee_name = self.employee_table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, "🗑️ Confirmar eliminación",
            f"¿Está seguro de que desea eliminar al empleado '{employee_name}'?\n\n"
            "⚠️ Esta acción eliminará también todas las vacaciones asociadas al empleado.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success = self.db_manager.delete_employee(employee_id)
                if success:
                    QMessageBox.information(self, "✅ Éxito", f"Empleado '{employee_name}' eliminado correctamente")
                    self.refresh_employees()
                    # Emitir señal para actualizar el calendario
                    self.employee_added.emit()
                else:
                    QMessageBox.warning(self, "❌ Error", "No se pudo eliminar el empleado")
            except Exception as e:
                QMessageBox.critical(self, "❌ Error", f"Error al eliminar empleado: {str(e)}")


class MainWindow(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.vacation_manager = VacationManager(self.db_manager)
        
        self.setup_ui()
        self.setup_menu()
        self.load_sample_data()
        
        # Verificar aniversarios después de que la UI esté lista
        QTimer.singleShot(100, self.check_anniversaries_on_startup)
    
    def check_anniversaries_on_startup(self):
        """Verifica aniversarios al iniciar la aplicación (solo una vez al día)"""
        try:
            # Usar la nueva función que solo se ejecuta una vez al día
            anniversary_employees = self.db_manager.check_and_update_anniversary_employees_daily()
            
            if anniversary_employees:
                message = "🎉 ¡Felicitaciones! Los siguientes empleados cumplieron años y recibieron días de vacaciones:\n\n"
                for emp in anniversary_employees:
                    message += f"👤 {emp['name']}: {emp['years_completed']} año(s) completado(s)\n"
                    message += f"   Días anteriores: {emp['old_days']} → Nuevos días: {emp['new_days']}\n\n"
                
                QMessageBox.information(self, "🎂 Aniversarios Detectados", message)
            else:
                print("📅 No se encontraron aniversarios para procesar hoy")
        except Exception as e:
            print(f"Error al verificar aniversarios: {e}")
    
    def setup_ui(self):
        """Configura la interfaz de usuario principal"""
        self.setWindowTitle("🏖️ Gestor de Vacaciones")
        self.setGeometry(100, 100, 1600, 1000)  # Ventana más grande
        self.setMinimumSize(1200, 800)  # Tamaño mínimo más grande
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                border-radius: 8px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                color: #495057;
                padding: 12px 20px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #007bff;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #6c757d;
                color: white;
            }
        """)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal con márgenes reducidos
        layout = QVBoxLayout()
        layout.setSpacing(10)  # Espaciado reducido
        layout.setContentsMargins(10, 10, 10, 10)  # Márgenes reducidos
        
        # Título principal más compacto
        title_label = QLabel("🏖️ Sistema de Gestión de Vacaciones")
        title_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))  # Tamaño reducido
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            color: #495057;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                stop:0 #e3f2fd, stop:1 #bbdefb);
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 5px;
        """)
        
        # Pestañas con política de expansión
        self.tab_widget = QTabWidget()
        self.tab_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        # Pestaña de calendario
        self.calendar_widget = VacationCalendarWidget(self.vacation_manager)
        self.tab_widget.addTab(self.calendar_widget, "📅 Calendario de Vacaciones")
        
        # Pestaña de empleados
        self.employee_widget = EmployeeManagementWidget(self.db_manager)
        self.tab_widget.addTab(self.employee_widget, "👥 Gestión de Empleados")
        
        # Pestaña de lista de vacaciones
        self.vacation_list_widget = VacationListView(self.vacation_manager)
        self.tab_widget.addTab(self.vacation_list_widget, "📋 Lista de Vacaciones")
        
        # Conectar señales para actualización automática
        self.calendar_widget.vacation_created.connect(self.on_vacation_created)
        self.employee_widget.employee_added.connect(self.on_employee_added)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.vacation_list_widget.vacation_updated.connect(self.on_vacation_updated)  # Conectar cambio de pestaña
        
        layout.addWidget(title_label)
        layout.addWidget(self.tab_widget)
        
        central_widget.setLayout(layout)
    
    def setup_menu(self):
        """Configura el menú de la aplicación"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background-color: #343a40;
                color: white;
                font-weight: bold;
            }
            QMenuBar::item {
                background-color: transparent;
                padding: 8px 12px;
            }
            QMenuBar::item:selected {
                background-color: #495057;
            }
            QMenu {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
        
        # Menú Archivo
        file_menu = menubar.addMenu("📁 Archivo")
        
        refresh_action = file_menu.addAction("🔄 Actualizar")
        refresh_action.triggered.connect(self.refresh_all)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction("🚪 Salir")
        exit_action.triggered.connect(self.close)
        
        # Menú Ayuda
        help_menu = menubar.addMenu("❓ Ayuda")
        
        about_action = help_menu.addAction("ℹ️ Acerca de")
        about_action.triggered.connect(self.show_about)
    
    def load_sample_data(self):
        """Carga datos de ejemplo para demostración"""
        employees = self.db_manager.get_all_employees()
        
        if not employees:
            # Crear algunos empleados de ejemplo
            sample_employees = [
                Employee(None, "Juan Pérez", "Desarrollador", date(2022, 1, 15)),
                Employee(None, "María García", "Diseñadora", date(2021, 6, 10)),
                Employee(None, "Carlos López", "Gerente", date(2020, 3, 20)),
                Employee(None, "Ana Martínez", "Analista", date(2023, 2, 8))
            ]
            
            for employee in sample_employees:
                self.db_manager.add_employee(employee)
            
            QMessageBox.information(self, "📊 Datos de ejemplo", 
                                  "Se han cargado empleados de ejemplo para demostración.")
        
        # Actualizar la interfaz
        self.calendar_widget.refresh_employees()
        self.vacation_list_widget.refresh_vacations()  # Actualizar lista de vacaciones inicialmente
    
    def refresh_all(self):
        """Actualiza todas las vistas"""
        self.calendar_widget.refresh_employees()
        self.calendar_widget.refresh_calendar()
        self.employee_widget.refresh_employees()
        self.vacation_list_widget.refresh_vacations()  # Agregar actualización de lista de vacaciones
    
    def on_vacation_created(self):
        """Maneja la creación de una nueva vacación"""
        print("🔄 DEBUG: on_vacation_created llamado")
        print("🔄 DEBUG: Actualizando todas las vistas...")
        self.refresh_all()
        print("✅ DEBUG: refresh_all completado")
    
    def on_employee_added(self):
        """Maneja la adición de un nuevo empleado"""
        # Actualizar automáticamente la lista de empleados en el calendario
        self.calendar_widget.refresh_employees()
    
    def on_tab_changed(self):
        """Maneja el cambio de pestaña para actualizar la lista de vacaciones"""
        current_index = self.tab_widget.currentIndex()
        if current_index == 2: # Índice de la pestaña de lista de vacaciones
            self.vacation_list_widget.refresh_vacations()
    
    def on_vacation_updated(self):
        """Maneja la actualización de vacaciones desde la lista"""
        self.calendar_widget.refresh_calendar()
        self.employee_widget.refresh_employees()
    
    def show_about(self):
        """Muestra el diálogo Acerca de"""
        QMessageBox.about(self, "ℹ️ Acerca de", 
                         "🏖️ Gestor de Vacaciones v1.0\n\n"
                         "Aplicación para la gestión de vacaciones de empleados.\n"
                         "Desarrollado con Python y PySide6.\n\n"
                         "✨ Características:\n"
                         "• Gestión completa de empleados\n"
                         "• Calendario interactivo de vacaciones\n"
                         "• Validación automática de conflictos\n"
                         "• Interfaz moderna y intuitiva")


def main():
    """Función principal de la aplicación"""
    app = QApplication(sys.argv)
    
    # Configurar estilo de la aplicación
    app.setStyle('Fusion')
    
    # Crear y mostrar la ventana principal
    window = MainWindow()
    window.show()
    
    # Ejecutar la aplicación
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
