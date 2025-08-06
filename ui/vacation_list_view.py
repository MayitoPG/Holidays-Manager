from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                                QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, 
                                QFrame, QSizePolicy, QDialog, QLineEdit, QCompleter, 
                                QMessageBox, QInputDialog, QFileDialog)
from PySide6.QtCore import Qt, Signal, QTimer, QStringListModel
from PySide6.QtGui import QColor
from datetime import date, datetime
from typing import Dict, List, Tuple, Optional
import pandas as pd
import os
from models.employee import Employee, Vacation
from backend.vacation_logic import VacationManager
from ui.vacation_dialog import VacationDialog


class VacationListView(QWidget):
    """Widget para mostrar la lista de vacaciones con funcionalidades de CRUD"""
    
    vacation_updated = Signal()  # Señal emitida cuando se actualiza una vacación
    
    def __init__(self, vacation_manager: VacationManager):
        super().__init__()
        self.vacation_manager = vacation_manager
        self.current_employee = None
        self.setup_ui()
        self.setup_connections()
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(8, 8, 8, 8)
        
        # Panel superior con título, filtros y botones
        top_panel = QHBoxLayout()
        
        # Título de la lista
        title_label = QLabel("📋 Lista de Vacaciones")
        title_label.setStyleSheet("""
            font-size: 16px; 
            font-weight: bold; 
            color: #495057; 
            margin-right: 15px;
        """)
        top_panel.addWidget(title_label)
        
        # Filtros por mes y año
        filter_label = QLabel("Filtrar por:")
        filter_label.setStyleSheet("font-size: 12px; color: #495057; margin-right: 5px;")
        top_panel.addWidget(filter_label)
        
        # Combo de meses
        self.month_combo = QComboBox()
        self.month_combo.setStyleSheet("""
            QComboBox {
                padding: 6px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
                min-width: 100px;
                color: #495057;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #495057;
                margin-right: 5px;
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
                padding: 6px;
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
        top_panel.addWidget(self.month_combo)
        
        # Combo de años
        self.year_combo = QComboBox()
        self.year_combo.setStyleSheet("""
            QComboBox {
                padding: 6px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
                min-width: 80px;
                color: #495057;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #495057;
                margin-right: 5px;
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
                padding: 6px;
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
        top_panel.addWidget(self.year_combo)
        
        # Campo de autocompletado para empleados
        self.employee_filter_edit = QLineEdit()
        self.employee_filter_edit.setPlaceholderText("Buscar empleado...")
        self.employee_filter_edit.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 1px solid #ced4da;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
                min-width: 120px;
                color: #495057;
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
        self.employee_completer.setMaxVisibleItems(10)
        
        # Aplicar estilos al popup del autocompletador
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
                padding: 6px;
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
        
        self.employee_filter_edit.setCompleter(self.employee_completer)
        top_panel.addWidget(self.employee_filter_edit)
        
        # Botón para limpiar filtros
        self.clear_filters_btn = QPushButton("🔄 Limpiar")
        self.clear_filters_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        top_panel.addWidget(self.clear_filters_btn)
        
        # Botón para añadir nueva vacación
        self.add_vacation_btn = QPushButton("➕ Nueva Vacación")
        self.add_vacation_btn.setStyleSheet("""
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
        top_panel.addWidget(self.add_vacation_btn)
        
        # Botón para editar vacación seleccionada
        self.edit_vacation_btn = QPushButton("✏️ Editar")
        self.edit_vacation_btn.setStyleSheet("""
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
        self.edit_vacation_btn.setEnabled(False)
        top_panel.addWidget(self.edit_vacation_btn)
        
        # Botón para eliminar vacación seleccionada
        self.delete_vacation_btn = QPushButton("🗑️ Eliminar")
        self.delete_vacation_btn.setStyleSheet("""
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
        self.delete_vacation_btn.setEnabled(False)
        top_panel.addWidget(self.delete_vacation_btn)
        
        # Botón para cambiar estado de vacación seleccionada
        self.change_status_btn = QPushButton("🔄 Cambiar Estado")
        self.change_status_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #138496;
            }
            QPushButton:pressed {
                background-color: #117a8b;
            }
            QPushButton:disabled {
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)
        self.change_status_btn.setEnabled(False)
        top_panel.addWidget(self.change_status_btn)
        
        # Botón para exportar a Excel
        self.export_excel_btn = QPushButton("📊 Exportar Excel")
        self.export_excel_btn.setStyleSheet("""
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
            QPushButton:disabled {
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)
        top_panel.addWidget(self.export_excel_btn)
        
        # Espaciador para empujar botones a la derecha
        top_panel.addStretch()
        
        layout.addLayout(top_panel)
        
        # Tabla de vacaciones con política de expansión
        self.vacation_table = QTableWidget()
        self.vacation_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.vacation_table.setColumnCount(6)
        self.vacation_table.setHorizontalHeaderLabels([
            "ID", "Empleado", "Fecha Inicio", "Fecha Fin", "Días", "Estado"
        ])
        
        # Configurar tabla
        header = self.vacation_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        # Configurar selección
        self.vacation_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.vacation_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # Conectar doble clic para cambio de estado
        self.vacation_table.cellDoubleClicked.connect(self.on_cell_double_clicked)
        
        # Estilo para la tabla mejorado
        self.vacation_table.setStyleSheet("""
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
        self.vacation_table.setAlternatingRowColors(True)
        
        # Indicador de filtros activos
        self.filter_info = QLabel()
        self.filter_info.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #6c757d;
                padding: 4px;
                background-color: #f8f9fa;
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.filter_info)
        
        layout.addWidget(self.vacation_table)
        self.setLayout(layout)
    
    def setup_connections(self):
        """Configura las conexiones de señales"""
        self.add_vacation_btn.clicked.connect(self.add_vacation)
        self.edit_vacation_btn.clicked.connect(self.edit_vacation)
        self.delete_vacation_btn.clicked.connect(self.delete_vacation)
        self.change_status_btn.clicked.connect(self.change_vacation_status)
        self.export_excel_btn.clicked.connect(self.export_to_excel)
        self.vacation_table.itemSelectionChanged.connect(self.on_selection_changed)
        
        # Conectar filtros
        self.month_combo.currentIndexChanged.connect(self.apply_filters)
        self.year_combo.currentIndexChanged.connect(self.apply_filters)
        self.employee_filter_edit.textChanged.connect(self.on_employee_filter_text_changed)
        self.employee_completer.activated.connect(self.on_employee_selected)
        self.clear_filters_btn.clicked.connect(self.clear_filters)
        
        # Inicializar filtros
        self.initialize_filters()
    
    def on_selection_changed(self):
        """Maneja el cambio de selección en la tabla"""
        has_selection = len(self.vacation_table.selectedItems()) > 0
        self.edit_vacation_btn.setEnabled(has_selection)
        self.delete_vacation_btn.setEnabled(has_selection)
        self.change_status_btn.setEnabled(has_selection)
    
    def on_cell_double_clicked(self, row, column):
        """Maneja el doble clic en una celda de la tabla"""
        if column == 5:  # Columna de estado
            vacation = self.get_selected_vacation()
            if vacation:
                self.show_status_dialog(vacation, row)
    
    def show_status_dialog(self, vacation, row):
        """Muestra el diálogo de cambio de estado"""
        current_status = vacation.status
        status_options = ["pending", "approved", "cancelled"]
        
        # Mapear estados a nombres en español
        status_names = {
            "pending": "Pendiente",
            "approved": "Aprobada", 
            "cancelled": "Cancelada"
        }
        
        # Crear lista de opciones excluyendo el estado actual
        available_options = []
        for status in status_options:
            if status != current_status:
                available_options.append(status_names[status])
        
        if not available_options:
            QMessageBox.information(self, "Información", "No hay otros estados disponibles para cambiar")
            return
        
        # Mostrar diálogo de selección
        new_status_name, ok = QInputDialog.getItem(
            self,
            "🔄 Cambiar Estado de Vacación",
            f"Estado actual: <b>{status_names.get(current_status, current_status)}</b><br><br>"
            f"Seleccione el nuevo estado:",
            available_options,
            0,  # Índice por defecto
            False  # No editable
        )
        
        if ok and new_status_name:
            # Convertir nombre en español de vuelta a código
            status_code = None
            for code, name in status_names.items():
                if name == new_status_name:
                    status_code = code
                    break
            
            if status_code:
                try:
                    # Actualizar el estado en la base de datos
                    vacation.status = status_code
                    success = self.vacation_manager.db_manager.update_vacation(vacation)
                    
                    if success:
                        # Actualizar solo la celda de estado
                        self.update_status_cell(row, status_code)
                        self.vacation_updated.emit()
                        
                        QMessageBox.information(
                            self, 
                            "✅ Éxito", 
                            f"Estado cambiado exitosamente de <b>{status_names.get(current_status, current_status)}</b> "
                            f"a <b>{new_status_name}</b>"
                        )
                    else:
                        QMessageBox.warning(self, "❌ Error", "No se pudo actualizar el estado de la vacación")
                        
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Error al cambiar el estado: {str(e)}")
    
    def update_status_cell(self, row, new_status):
        """Actualiza solo la celda de estado en la tabla"""
        status_text = {
            "approved": "✅ Aprobada",
            "pending": "⏳ Pendiente", 
            "cancelled": "❌ Cancelada"
        }.get(new_status, new_status)
        
        status_item = QTableWidgetItem(status_text)
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        status_item.setFlags(status_item.flags() | Qt.ItemFlag.ItemIsEditable)
        
        # Aplicar color según el estado con colores más contrastantes
        if new_status == "approved":
            status_item.setBackground(QColor(0, 128, 0))  # Verde oscuro
            status_item.setForeground(QColor(255, 255, 255))  # Blanco
        elif new_status == "pending":
            status_item.setBackground(QColor(255, 140, 0))  # Naranja oscuro
            status_item.setForeground(QColor(255, 255, 255))  # Blanco
        elif new_status == "cancelled":
            status_item.setBackground(QColor(139, 0, 0))  # Rojo oscuro
            status_item.setForeground(QColor(255, 255, 255))  # Blanco
        
        self.vacation_table.setItem(row, 5, status_item)
    
    def get_selected_vacation(self):
        """Obtiene la vacación seleccionada en la tabla"""
        selected_items = self.vacation_table.selectedItems()
        if not selected_items:
            return None
        
        row = selected_items[0].row()
        vacation_id = int(self.vacation_table.item(row, 0).text())
        return self.vacation_manager.db_manager.get_vacation_by_id(vacation_id)
    
    def change_vacation_status(self):
        """Cambia el estado de la vacación seleccionada"""
        vacation = self.get_selected_vacation()
        if vacation:
            selected_items = self.vacation_table.selectedItems()
            row = selected_items[0].row()
            self.show_status_dialog(vacation, row)
    
    def add_vacation(self):
        """Abre el diálogo para añadir una nueva vacación con coherencia visual"""
        dialog = VacationDialog(self, self.vacation_manager)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                employee_id = dialog.employee_id
                start_date = dialog.start_date
                end_date = dialog.end_date
                status = dialog.status
                
                success, message, vacation = self.vacation_manager.create_vacation(
                    employee_id, start_date, end_date, status
                )
                
                if success:
                    QMessageBox.information(self, "✅ Éxito", message)
                    self.refresh_vacations()
                    self.vacation_updated.emit()
                else:
                    QMessageBox.warning(self, "❌ Error", message)
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al crear la vacación: {str(e)}")
    
    def edit_vacation(self):
        """Edita la vacación seleccionada usando el nuevo diálogo"""
        vacation = self.get_selected_vacation()
        if not vacation:
            return
        
        dialog = VacationDialog(self, self.vacation_manager, vacation)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                # Actualizar la vacación
                vacation.employee_id = dialog.employee_id
                vacation.start_date = dialog.start_date
                vacation.end_date = dialog.end_date
                vacation.status = dialog.status
                
                # Recalcular días
                vacation.days_count = self.vacation_manager.calculate_working_days(
                    vacation.start_date, vacation.end_date
                )
                
                success = self.vacation_manager.db_manager.update_vacation(vacation)
                
                if success:
                    QMessageBox.information(self, "✅ Éxito", "Vacación actualizada exitosamente")
                    self.refresh_vacations()
                    self.vacation_updated.emit()
                else:
                    QMessageBox.warning(self, "❌ Error", "No se pudo actualizar la vacación")
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al editar la vacación: {str(e)}")

    def delete_vacation(self):
        """Elimina la vacación seleccionada"""
        vacation = self.get_selected_vacation()
        if not vacation:
            return
        
        reply = QMessageBox.question(
            self,
            "🗑️ Confirmar Eliminación",
            f"¿Está seguro de que desea eliminar la vacación de {self.get_employee_name(vacation.employee_id)} "
            f"del {vacation.start_date.strftime('%d/%m/%Y')} al {vacation.end_date.strftime('%d/%m/%Y')}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success, message = self.vacation_manager.delete_vacation(vacation.id)
                
                if success:
                    QMessageBox.information(self, "✅ Éxito", message)
                    self.refresh_vacations()
                    self.vacation_updated.emit()
                else:
                    QMessageBox.warning(self, "❌ Error", message)
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al eliminar la vacación: {str(e)}")

    def get_employee_name(self, employee_id):
        """Obtiene el nombre de un empleado por su ID"""
        employee = self.vacation_manager.db_manager.get_employee_by_id(employee_id)
        return employee.name if employee else "Empleado desconocido"
    
    def apply_filters(self):
        """Aplica los filtros seleccionados"""
        self.refresh_vacations()
        self.update_filter_info()
    
    def update_filter_info(self):
        """Actualiza la información de filtros activos"""
        month_text = self.month_combo.currentText()
        year_text = self.year_combo.currentText()
        employee_text = self.employee_filter_edit.text()
        
        filters = []
        if month_text != "Todos":
            filters.append(f"Mes: {month_text}")
        if year_text != "Todos":
            filters.append(f"Año: {year_text}")
        if employee_text:
            filters.append(f"Empleado: {employee_text}")
        
        if filters:
            self.filter_info.setText(f"🔍 Filtros activos: {' | '.join(filters)}")
        else:
            self.filter_info.setText("")
    
    def clear_filters(self):
        """Limpia todos los filtros"""
        self.month_combo.setCurrentText("Todos")
        self.year_combo.setCurrentText("Todos")
        self.employee_filter_edit.clear()
        self.apply_filters()
    
    def get_filtered_vacations(self):
        """Obtiene las vacaciones filtradas según los criterios seleccionados"""
        all_vacations = self.vacation_manager.db_manager.get_all_vacations()
        filtered_vacations = []
        
        # Obtener filtros
        selected_month = self.month_combo.currentText()
        selected_year = self.year_combo.currentText()
        employee_filter = self.employee_filter_edit.text().strip()
        
        for vacation in all_vacations:
            # Filtrar por mes
            if selected_month != "Todos":
                month_name = vacation.start_date.strftime("%B")
                if month_name != selected_month:
                    continue
            
            # Filtrar por año
            if selected_year != "Todos":
                year_str = str(vacation.start_date.year)
                if year_str != selected_year:
                    continue
            
            # Filtrar por empleado
            if employee_filter:
                employee_name = self.get_employee_name(vacation.employee_id)
                if employee_filter.lower() not in employee_name.lower():
                    continue
            
            filtered_vacations.append(vacation)
        
        return filtered_vacations
    
    def load_employee_filter(self):
        """Carga la lista de empleados en el filtro"""
        employees = self.vacation_manager.db_manager.get_all_employees()
        employee_names = [f"{employee.name} - {employee.position}" for employee in employees]
        
        # Crear modelo para el autocompletador
        model = QStringListModel(employee_names)
        self.employee_completer.setModel(model)
    
    def on_employee_filter_text_changed(self, text):
        """Maneja el cambio de texto en el filtro de empleados"""
        # Aplicar filtros automáticamente cuando se escribe
        QTimer.singleShot(300, self.apply_filters)
    
    def on_employee_selected(self, employee_name):
        """Maneja la selección de un empleado en el filtro"""
        self.employee_filter_edit.setText(employee_name)
        self.apply_filters()
    
    def load_available_years(self):
        """Carga los años disponibles en el filtro"""
        all_vacations = self.vacation_manager.db_manager.get_all_vacations()
        years = set()
        
        for vacation in all_vacations:
            years.add(vacation.start_date.year)
            years.add(vacation.end_date.year)
        
        # Agregar el año actual si no está en los datos
        current_year = datetime.now().year
        years.add(current_year)
        
        years = sorted(years, reverse=True)
        self.year_combo.clear()
        self.year_combo.addItem("Todos")
        for year in years:
            self.year_combo.addItem(str(year))
        
        # Establecer el año actual como seleccionado
        current_year_index = self.year_combo.findText(str(current_year))
        if current_year_index >= 0:
            self.year_combo.setCurrentIndex(current_year_index)
    
    def load_available_months(self):
        """Carga los meses disponibles en el filtro"""
        all_vacations = self.vacation_manager.db_manager.get_all_vacations()
        months = set()
        
        for vacation in all_vacations:
            months.add(vacation.start_date.strftime("%B"))
            months.add(vacation.end_date.strftime("%B"))
        
        # Agregar el mes actual si no está en los datos
        current_month = datetime.now().strftime("%B")
        months.add(current_month)
        
        # Ordenar meses cronológicamente
        month_order = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        
        sorted_months = [month for month in month_order if month in months]
        
        self.month_combo.clear()
        self.month_combo.addItem("Todos")
        for month in sorted_months:
            self.month_combo.addItem(month)
        
        # Establecer el mes actual como seleccionado
        current_month_index = self.month_combo.findText(current_month)
        if current_month_index >= 0:
            self.month_combo.setCurrentIndex(current_month_index)
    
    def refresh_dynamic_filters(self):
        """Actualiza los filtros dinámicos basados en los datos disponibles"""
        self.load_available_years()
        self.load_available_months()
        self.load_employee_filter()
    
    def initialize_filters(self):
        """Inicializa los filtros con los datos disponibles"""
        self.refresh_dynamic_filters()
        self.refresh_vacations()
    
    def set_employee(self, employee: Employee):
        """Establece el empleado actual"""
        self.current_employee = employee
        self.refresh_vacations()
    
    def refresh_vacations(self):
        """Actualiza la lista de vacaciones en la tabla"""
        filtered_vacations = self.get_filtered_vacations()
        
        # Limpiar tabla
        self.vacation_table.setRowCount(0)
        
        # Llenar tabla con vacaciones filtradas
        for row, vacation in enumerate(filtered_vacations):
            self.vacation_table.insertRow(row)
            
            # ID
            id_item = QTableWidgetItem(str(vacation.id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.vacation_table.setItem(row, 0, id_item)
            
            # Empleado
            employee_name = self.get_employee_name(vacation.employee_id)
            employee_item = QTableWidgetItem(employee_name)
            employee_item.setFlags(employee_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.vacation_table.setItem(row, 1, employee_item)
            
            # Fecha inicio
            start_date_item = QTableWidgetItem(vacation.start_date.strftime('%d/%m/%Y'))
            start_date_item.setFlags(start_date_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.vacation_table.setItem(row, 2, start_date_item)
            
            # Fecha fin
            end_date_item = QTableWidgetItem(vacation.end_date.strftime('%d/%m/%Y'))
            end_date_item.setFlags(end_date_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.vacation_table.setItem(row, 3, end_date_item)
            
            # Días
            days_item = QTableWidgetItem(str(vacation.days_count))
            days_item.setFlags(days_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            days_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.vacation_table.setItem(row, 4, days_item)
            
            # Estado
            status_text = {
                "approved": "✅ Aprobada",
                "pending": "⏳ Pendiente", 
                "cancelled": "❌ Cancelada"
            }.get(vacation.status, vacation.status)
            
            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setFlags(status_item.flags() | Qt.ItemFlag.ItemIsEditable)
            
            # Aplicar color según el estado con colores más contrastantes
            if vacation.status == "approved":
                status_item.setBackground(QColor(0, 128, 0))  # Verde oscuro
                status_item.setForeground(QColor(255, 255, 255))  # Blanco
            elif vacation.status == "pending":
                status_item.setBackground(QColor(255, 140, 0))  # Naranja oscuro
                status_item.setForeground(QColor(255, 255, 255))  # Blanco
            elif vacation.status == "cancelled":
                status_item.setBackground(QColor(139, 0, 0))  # Rojo oscuro
                status_item.setForeground(QColor(255, 255, 255))  # Blanco
            
            self.vacation_table.setItem(row, 5, status_item)
    
    def refresh(self):
        """Actualiza completamente la vista"""
        self.refresh_dynamic_filters()
        self.refresh_vacations()
        self.update_filter_info()
    
    def export_to_excel(self):
        """Exporta la lista de vacaciones a un archivo Excel"""
        try:
            # Obtener las vacaciones filtradas actuales
            filtered_vacations = self.get_filtered_vacations()
            
            if not filtered_vacations:
                QMessageBox.warning(self, "⚠️ Advertencia", "No hay vacaciones para exportar.")
                return
            
            # Crear datos para el DataFrame
            data = []
            for vacation in filtered_vacations:
                employee_name = self.get_employee_name(vacation.employee_id)
                
                # Mapear estados a español
                status_names = {
                    "approved": "Aprobada",
                    "pending": "Pendiente", 
                    "cancelled": "Cancelada"
                }
                status_text = status_names.get(vacation.status, vacation.status)
                
                data.append({
                    'ID': vacation.id,
                    'Empleado': employee_name,
                    'Fecha Inicio': vacation.start_date.strftime('%d/%m/%Y'),
                    'Fecha Fin': vacation.end_date.strftime('%d/%m/%Y'),
                    'Días': vacation.days_count,
                    'Estado': status_text
                })
            
            # Crear DataFrame
            df = pd.DataFrame(data)
            
            # Solicitar ubicación del archivo
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Guardar archivo Excel",
                f"vacaciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                "Archivos Excel (*.xlsx);;Todos los archivos (*)"
            )
            
            if file_path:
                # Exportar a Excel
                with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='Vacaciones', index=False)
                    
                    # Obtener el workbook y worksheet para formatear
                    workbook = writer.book
                    worksheet = writer.sheets['Vacaciones']
                    
                    # Ajustar ancho de columnas automáticamente
                    for column in worksheet.columns:
                        max_length = 0
                        column_letter = column[0].column_letter
                        for cell in column:
                            try:
                                if len(str(cell.value)) > max_length:
                                    max_length = len(str(cell.value))
                            except:
                                pass
                        adjusted_width = min(max_length + 2, 50)
                        worksheet.column_dimensions[column_letter].width = adjusted_width
                
                QMessageBox.information(
                    self, 
                    "✅ Éxito", 
                    f"Archivo Excel exportado exitosamente:\n{file_path}\n\n"
                    f"Total de vacaciones exportadas: {len(filtered_vacations)}"
                )
                
        except Exception as e:
            QMessageBox.critical(
                self, 
                "❌ Error", 
                f"Error al exportar a Excel:\n{str(e)}"
            ) 