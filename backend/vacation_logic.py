from datetime import date, timedelta
from typing import List, Tuple, Optional, Dict
from models.employee import Employee, Vacation
from backend.db_access import DatabaseManager


class VacationManager:
    """Clase que maneja toda la lógica de negocio relacionada con vacaciones"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
    
    def calculate_working_days(self, start_date: date, end_date: date) -> int:
        """Calcula los días laborables entre dos fechas (excluye fines de semana)"""
        if start_date > end_date:
            return 0
        
        working_days = 0
        current_date = start_date
        
        while current_date <= end_date:
            # 0 = Lunes, 6 = Domingo
            if current_date.weekday() < 5:  # Lunes a Viernes
                working_days += 1
            current_date += timedelta(days=1)
        
        return working_days
    
    def check_employee_eligibility(self, employee: Employee) -> Tuple[bool, str]:
        """Verifica si un empleado es elegible para tomar vacaciones"""
        # Verificar que vacation_days_available no sea None y sea mayor que 0
        if employee.vacation_days_available is None or employee.vacation_days_available <= 0:
            return False, "El empleado no tiene días de vacaciones disponibles"
        
        return True, "Empleado elegible para vacaciones"
    
    def check_vacation_conflicts(self, employee_id: int, start_date: date, 
                               end_date: date, exclude_vacation_id: Optional[int] = None) -> Tuple[bool, str]:
        """Verifica si hay conflictos de vacaciones para un empleado en un período"""
        # Obtener todas las vacaciones del empleado
        employee_vacations = self.db_manager.get_vacations_by_employee(employee_id)
        
        for vacation in employee_vacations:
            # Excluir la vacación actual si estamos editando
            if exclude_vacation_id and vacation.id == exclude_vacation_id:
                continue
            
            # Solo considerar vacaciones aprobadas y pendientes, ignorar canceladas
            if vacation.status == "cancelled":
                continue
            
            # Verificar solapamiento
            if self._dates_overlap(start_date, end_date, vacation.start_date, vacation.end_date):
                return False, f"Conflicto con vacaciones existentes del {vacation.start_date} al {vacation.end_date}"
        
        return True, "No hay conflictos de vacaciones"
    
    def check_company_wide_conflicts(self, start_date: date, end_date: date, 
                                   exclude_employee_id: Optional[int] = None) -> Tuple[bool, str, List[str]]:
        """Verifica conflictos de vacaciones a nivel de toda la empresa"""
        conflicting_employees = []
        
        # Obtener todas las vacaciones en el rango de fechas
        all_vacations = self.db_manager.get_vacations_in_date_range(start_date, end_date)
        
        for vacation in all_vacations:
            # Excluir el empleado actual si estamos editando
            if exclude_employee_id and vacation.employee_id == exclude_employee_id:
                continue
            
            # Solo considerar vacaciones aprobadas y pendientes, ignorar canceladas
            if vacation.status == "cancelled":
                continue
            
            # Verificar solapamiento
            if self._dates_overlap(start_date, end_date, vacation.start_date, vacation.end_date):
                employee = self.db_manager.get_employee_by_id(vacation.employee_id)
                if employee:
                    conflicting_employees.append(employee.name)
        
        if conflicting_employees:
            return False, f"Conflicto con vacaciones de: {', '.join(conflicting_employees)}", conflicting_employees
        
        return True, "No hay conflictos a nivel de empresa", []
    
    def _dates_overlap(self, start1: date, end1: date, start2: date, end2: date) -> bool:
        """Verifica si dos rangos de fechas se solapan"""
        return start1 <= end2 and start2 <= end1
    
    def validate_vacation_request(self, employee_id: int, start_date: date, 
                                end_date: date, exclude_vacation_id: Optional[int] = None) -> Tuple[bool, str]:
        """Valida una solicitud de vacaciones completa"""
        # Verificar que las fechas sean válidas
        if start_date > end_date:
            return False, "La fecha de inicio debe ser anterior a la fecha de fin"
        
        if start_date < date.today():
            return False, "No se pueden solicitar vacaciones en fechas pasadas"
        
        # Obtener el empleado
        employee = self.db_manager.get_employee_by_id(employee_id)
        if not employee:
            return False, "Empleado no encontrado"
        
        # Verificar elegibilidad
        is_eligible, eligibility_message = self.check_employee_eligibility(employee)
        if not is_eligible:
            return False, eligibility_message
        
        # Verificar conflictos de vacaciones del empleado
        no_conflicts, conflict_message = self.check_vacation_conflicts(
            employee_id, start_date, end_date, exclude_vacation_id
        )
        if not no_conflicts:
            return False, conflict_message
        
        # Verificar conflictos a nivel de empresa
        no_company_conflicts, company_message, _ = self.check_company_wide_conflicts(
            start_date, end_date, employee_id  # Usar employee_id en lugar de exclude_employee_id
        )
        if not no_company_conflicts:
            return False, company_message
        
        return True, "Solicitud de vacaciones válida"
    
    def create_vacation(self, employee_id: int, start_date: date, end_date: date, status: str = "approved") -> Tuple[bool, str, Optional[Vacation]]:
        """Crea un nuevo período de vacaciones"""
        # Validar la solicitud
        is_valid, message = self.validate_vacation_request(employee_id, start_date, end_date)
        if not is_valid:
            return False, message, None
        
        # Calcular días de vacaciones
        days_count = self.calculate_working_days(start_date, end_date)
        
        # Crear el objeto de vacaciones
        vacation = Vacation(
            id=None,
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date,
            days_count=days_count,
            status=status
        )
        
        # Guardar en la base de datos
        vacation_id = self.db_manager.add_vacation(vacation)
        vacation.id = vacation_id
        
        # Actualizar los días disponibles del empleado
        employee = self.db_manager.get_employee_by_id(employee_id)
        if employee:
            print(f"🔍 DEBUG: Empleado {employee.name}")
            print(f"🔍 DEBUG: Días antes: {employee.vacation_days_available}")
            print(f"🔍 DEBUG: Días de vacación: {days_count}")
            new_days_available = employee.vacation_days_available - days_count
            print(f"🔍 DEBUG: Días después: {new_days_available}")
            self.db_manager.update_employee_vacation_days(employee_id, new_days_available)
            print(f"🔍 DEBUG: Base de datos actualizada")
        
        return True, "Vacaciones creadas exitosamente", vacation
    
    def create_vacation_with_conflicts(self, employee_id: int, start_date: date, end_date: date, status: str = "approved") -> Tuple[bool, str, Optional[Vacation]]:
        """Crea un nuevo período de vacaciones permitiendo conflictos de empresa"""
        # Verificar que las fechas sean válidas
        if start_date > end_date:
            return False, "La fecha de inicio debe ser anterior a la fecha de fin"
        
        if start_date < date.today():
            return False, "No se pueden solicitar vacaciones en fechas pasadas"
        
        # Obtener el empleado
        employee = self.db_manager.get_employee_by_id(employee_id)
        if not employee:
            return False, "Empleado no encontrado"
        
        # Verificar elegibilidad
        is_eligible, eligibility_message = self.check_employee_eligibility(employee)
        if not is_eligible:
            return False, eligibility_message
        
        # Verificar conflictos de vacaciones del empleado (no permitir conflictos del mismo empleado)
        no_conflicts, conflict_message = self.check_vacation_conflicts(
            employee_id, start_date, end_date
        )
        if not no_conflicts:
            return False, conflict_message
        
        # Calcular días de vacaciones
        days_count = self.calculate_working_days(start_date, end_date)
        
        # Crear el objeto de vacaciones
        vacation = Vacation(
            id=None,
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date,
            days_count=days_count,
            status=status
        )
        
        # Guardar en la base de datos
        vacation_id = self.db_manager.add_vacation(vacation)
        vacation.id = vacation_id
        
        # Actualizar los días disponibles del empleado
        employee = self.db_manager.get_employee_by_id(employee_id)
        if employee:
            new_days_available = employee.vacation_days_available - days_count
            self.db_manager.update_employee_vacation_days(employee_id, new_days_available)
        
        return True, "Vacaciones creadas exitosamente", vacation
    
    def delete_vacation(self, vacation_id: int) -> Tuple[bool, str]:
        """Elimina un período de vacaciones y restaura los días al empleado"""
        # Obtener la vacación
        all_vacations = self.db_manager.get_all_vacations()
        vacation_to_delete = None
        
        for vacation in all_vacations:
            if vacation.id == vacation_id:
                vacation_to_delete = vacation
                break
        
        if not vacation_to_delete:
            return False, "Vacación no encontrada"
        
        # Eliminar de la base de datos
        self.db_manager.delete_vacation(vacation_id)
        
        # Restaurar días al empleado
        employee = self.db_manager.get_employee_by_id(vacation_to_delete.employee_id)
        if employee:
            new_days_available = employee.vacation_days_available + vacation_to_delete.days_count
            self.db_manager.update_employee_vacation_days(vacation_to_delete.employee_id, new_days_available)
        
        return True, "Vacaciones eliminadas exitosamente"
    
    def get_vacations_for_month(self, year: int, month: int) -> Dict[date, List[Tuple[str, str]]]:
        """Obtiene todas las vacaciones para un mes específico organizadas por fecha"""
        # Calcular el rango del mes
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            end_date = date(year, month + 1, 1) - timedelta(days=1)
        
        # Obtener todas las vacaciones en el rango
        vacations = self.db_manager.get_vacations_in_date_range(start_date, end_date)
        
        # Organizar por fecha
        vacations_by_date = {}
        
        for vacation in vacations:
            employee = self.db_manager.get_employee_by_id(vacation.employee_id)
            if employee:
                current_date = vacation.start_date
                while current_date <= vacation.end_date:
                    if current_date.month == month and current_date.year == year:
                        if current_date not in vacations_by_date:
                            vacations_by_date[current_date] = []
                        # Usar iniciales si están disponibles, sino nombre completo
                        display_name = employee.get_display_name()
                        vacations_by_date[current_date].append((display_name, vacation.status))
                    current_date += timedelta(days=1)
        
        return vacations_by_date
    
    def get_employee_vacation_summary(self, employee_id: int) -> Dict[str, any]:
        """Obtiene un resumen de las vacaciones de un empleado"""
        employee = self.db_manager.get_employee_by_id(employee_id)
        if not employee:
            return None
        
        # Obtener todas las vacaciones del empleado
        vacations = self.db_manager.get_vacations_by_employee(employee_id)
        
        # Calcular estadísticas usando días disponibles
        days_available = employee.vacation_days_available
        is_eligible = days_available > 0  # Simplificado: elegible si tiene días disponibles
        
        return {
            'employee': employee,
            'days_available': days_available,
            'is_eligible': is_eligible,
            'vacations': vacations
        }
    
    def get_vacations_for_date(self, target_date: date) -> List[Vacation]:
        """Obtiene todas las vacaciones para una fecha específica"""
        # Obtener todas las vacaciones que incluyen esta fecha
        all_vacations = self.db_manager.get_vacations_in_date_range(target_date, target_date)
        
        # Filtrar solo las que incluyen exactamente esta fecha
        vacations_for_date = []
        for vacation in all_vacations:
            if vacation.start_date <= target_date <= vacation.end_date:
                vacations_for_date.append(vacation)
        
        return vacations_for_date
    
    def get_employee_name(self, employee_id: int) -> str:
        """Obtiene el nombre de un empleado por su ID"""
        employee = self.db_manager.get_employee_by_id(employee_id)
        if employee:
            return employee.name
        return "Empleado desconocido" 