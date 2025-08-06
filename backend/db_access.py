import sqlite3
import os
from datetime import date, datetime
from typing import List, Optional, Tuple
from models.employee import Employee, Vacation


class DatabaseManager:
    """Clase para manejar todas las operaciones de base de datos"""
    
    def __init__(self, db_path: str = "data/database.db"):
        self.db_path = db_path
        self._ensure_data_directory()
        self._create_tables()
    
    def _ensure_data_directory(self):
        """Asegura que el directorio data existe"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _create_tables(self):
        """Crea las tablas necesarias si no existen"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Tabla de empleados
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    position TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    vacation_days_available INTEGER DEFAULT 15,
                    initials TEXT,
                    last_anniversary_processed TEXT
                )
            ''')
            
            # Tabla de vacaciones
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vacations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id INTEGER NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT NOT NULL,
                    days_count INTEGER NOT NULL,
                    status TEXT DEFAULT 'approved',
                    FOREIGN KEY (employee_id) REFERENCES employees (id)
                )
            ''')
            
            # Tabla para controlar la última verificación diaria de aniversarios
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            ''')
            
            # Agregar columna initials si no existe (para compatibilidad con bases de datos existentes)
            try:
                cursor.execute('ALTER TABLE employees ADD COLUMN initials TEXT')
            except sqlite3.OperationalError:
                # La columna ya existe
                pass
            
            # Agregar columna last_anniversary_processed si no existe
            try:
                cursor.execute('ALTER TABLE employees ADD COLUMN last_anniversary_processed TEXT')
            except sqlite3.OperationalError:
                # La columna ya existe
                pass
            
            conn.commit()
    
    def add_employee(self, employee: Employee) -> int:
        """Agrega un nuevo empleado y retorna su ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO employees (name, position, start_date, vacation_days_available, initials, last_anniversary_processed)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                employee.name,
                employee.position,
                employee.start_date.isoformat(),
                employee.vacation_days_available,
                employee.initials,
                employee.last_anniversary_processed.isoformat() if employee.last_anniversary_processed else None
            ))
            conn.commit()
            return cursor.lastrowid
    
    def get_all_employees(self) -> List[Employee]:
        """Obtiene todos los empleados"""
        print("🔄 DEBUG: Leyendo empleados de la base de datos...")
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM employees ORDER BY name')
            rows = cursor.fetchall()
            
            employees = []
            for row in rows:
                employee_data = {
                    'id': row[0],
                    'name': row[1],
                    'position': row[2],
                    'start_date': row[3],
                    'vacation_days_available': row[4],
                    'initials': row[5] if len(row) > 5 else None,
                    'last_anniversary_processed': row[6] if len(row) > 6 else None
                }
                print(f"   🔍 DEBUG: Empleado {employee_data['name']} (ID: {employee_data['id']}) - Días en DB: {employee_data['vacation_days_available']}")
                employees.append(Employee.from_dict(employee_data))
            
            print(f"✅ DEBUG: Leídos {len(employees)} empleados de la base de datos")
            return employees
    
    def get_employee_by_id(self, employee_id: int) -> Optional[Employee]:
        """Obtiene un empleado por su ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM employees WHERE id = ?', (employee_id,))
            row = cursor.fetchone()
            
            if row:
                employee_data = {
                    'id': row[0],
                    'name': row[1],
                    'position': row[2],
                    'start_date': row[3],
                    'vacation_days_available': row[4],
                    'initials': row[5] if len(row) > 5 else None,
                    'last_anniversary_processed': row[6] if len(row) > 6 else None
                }
                return Employee.from_dict(employee_data)
            
            return None
    
    def update_employee_vacation_days(self, employee_id: int, days_available: int):
        """Actualiza los días de vacaciones disponibles de un empleado"""
        print(f"🔧 DEBUG: Actualizando empleado ID {employee_id} a {days_available} días")
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE employees 
                SET vacation_days_available = ? 
                WHERE id = ?
            ''', (days_available, employee_id))
            conn.commit()
            print(f"✅ DEBUG: Base de datos actualizada para empleado ID {employee_id}")
    
    def add_vacation(self, vacation: Vacation) -> int:
        """Agrega un nuevo período de vacaciones y retorna su ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO vacations (employee_id, start_date, end_date, days_count, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                vacation.employee_id,
                vacation.start_date.isoformat(),
                vacation.end_date.isoformat(),
                vacation.days_count,
                vacation.status
            ))
            conn.commit()
            return cursor.lastrowid
    
    def get_vacations_by_employee(self, employee_id: int) -> List[Vacation]:
        """Obtiene todas las vacaciones de un empleado"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM vacations 
                WHERE employee_id = ? 
                ORDER BY start_date
            ''', (employee_id,))
            rows = cursor.fetchall()
            
            vacations = []
            for row in rows:
                vacation_data = {
                    'id': row[0],
                    'employee_id': row[1],
                    'start_date': row[2],
                    'end_date': row[3],
                    'days_count': row[4],
                    'status': row[5]
                }
                vacations.append(Vacation.from_dict(vacation_data))
            
            return vacations
    
    def get_all_vacations(self) -> List[Vacation]:
        """Obtiene todas las vacaciones de todos los empleados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM vacations ORDER BY start_date')
            rows = cursor.fetchall()
            
            vacations = []
            for row in rows:
                vacation_data = {
                    'id': row[0],
                    'employee_id': row[1],
                    'start_date': row[2],
                    'end_date': row[3],
                    'days_count': row[4],
                    'status': row[5]
                }
                vacations.append(Vacation.from_dict(vacation_data))
            
            return vacations
    
    def get_vacations_in_date_range(self, start_date: date, end_date: date) -> List[Vacation]:
        """Obtiene todas las vacaciones en un rango de fechas"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM vacations 
                WHERE (start_date <= ? AND end_date >= ?) 
                   OR (start_date <= ? AND end_date >= ?)
                   OR (start_date >= ? AND end_date <= ?)
                ORDER BY start_date
            ''', (
                end_date.isoformat(), start_date.isoformat(),
                end_date.isoformat(), start_date.isoformat(),
                start_date.isoformat(), end_date.isoformat()
            ))
            rows = cursor.fetchall()
            
            vacations = []
            for row in rows:
                vacation_data = {
                    'id': row[0],
                    'employee_id': row[1],
                    'start_date': row[2],
                    'end_date': row[3],
                    'days_count': row[4],
                    'status': row[5]
                }
                vacations.append(Vacation.from_dict(vacation_data))
            
            return vacations
    
    def delete_vacation(self, vacation_id: int):
        """Elimina un período de vacaciones"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM vacations WHERE id = ?', (vacation_id,))
            conn.commit()
    
    def get_vacation_by_id(self, vacation_id: int) -> Optional[Vacation]:
        """Obtiene una vacación por su ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM vacations WHERE id = ?', (vacation_id,))
            row = cursor.fetchone()
            
            if row:
                vacation_data = {
                    'id': row[0],
                    'employee_id': row[1],
                    'start_date': row[2],
                    'end_date': row[3],
                    'days_count': row[4],
                    'status': row[5]
                }
                return Vacation.from_dict(vacation_data)
            return None
    
    def update_vacation(self, vacation: Vacation) -> bool:
        """Actualiza una vacación existente"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE vacations 
                    SET employee_id = ?, start_date = ?, end_date = ?, 
                        days_count = ?, status = ?
                    WHERE id = ?
                ''', (
                    vacation.employee_id,
                    vacation.start_date.isoformat(),
                    vacation.end_date.isoformat(),
                    vacation.days_count,
                    vacation.status,
                    vacation.id
                ))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar vacación: {e}")
            return False
    
    def get_employee_vacation_days_available(self, employee_id: int) -> int:
        """Obtiene los días de vacaciones disponibles de un empleado"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT vacation_days_available FROM employees WHERE id = ?', (employee_id,))
            row = cursor.fetchone()
            return row[0] if row else 0
    
    def delete_employee(self, employee_id: int) -> bool:
        """Elimina un empleado y todas sus vacaciones asociadas"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Primero eliminar todas las vacaciones del empleado
                cursor.execute('DELETE FROM vacations WHERE employee_id = ?', (employee_id,))
                
                # Luego eliminar el empleado
                cursor.execute('DELETE FROM employees WHERE id = ?', (employee_id,))
                
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al eliminar empleado: {e}")
            return False
    
    def update_employee(self, employee: Employee) -> bool:
        """Actualiza los datos de un empleado"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE employees 
                    SET name = ?, position = ?, start_date = ?, 
                        vacation_days_available = ?, initials = ?, last_anniversary_processed = ?
                    WHERE id = ?
                ''', (
                    employee.name,
                    employee.position,
                    employee.start_date.isoformat(),
                    employee.vacation_days_available,
                    employee.initials,
                    employee.last_anniversary_processed.isoformat() if employee.last_anniversary_processed else None,
                    employee.id
                ))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error al actualizar empleado: {e}")
            return False
    
    def check_initials_unique(self, initials: str, exclude_employee_id: Optional[int] = None) -> bool:
        """Verifica que las iniciales sean únicas"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            if exclude_employee_id:
                cursor.execute('SELECT COUNT(*) FROM employees WHERE initials = ? AND id != ?', 
                             (initials, exclude_employee_id))
            else:
                cursor.execute('SELECT COUNT(*) FROM employees WHERE initials = ?', (initials,))
            
            count = cursor.fetchone()[0]
            return count == 0
    
    def get_employee_by_initials(self, initials: str) -> Optional[Employee]:
        """Obtiene un empleado por sus iniciales"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM employees WHERE initials = ?', (initials,))
            row = cursor.fetchone()
            
            if row:
                employee_data = {
                    'id': row[0],
                    'name': row[1],
                    'position': row[2],
                    'start_date': row[3],
                    'vacation_days_available': row[4],
                    'initials': row[5] if len(row) > 5 else None
                }
                return Employee.from_dict(employee_data)
            
            return None
    
    def update_employee_vacation_days_by_years(self, employee_id: int) -> bool:
        """Actualiza los días de vacaciones de un empleado basándose en años completos trabajados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Obtener la fecha de inicio del empleado
            cursor.execute('SELECT start_date FROM employees WHERE id = ?', (employee_id,))
            row = cursor.fetchone()
            
            if not row:
                return False
            
            start_date_str = row[0]
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            current_date = date.today()
            
            # Calcular años completos trabajados
            years_worked = (current_date - start_date).days / 365.25
            complete_years = int(years_worked)  # Solo años completos
            
            # Calcular días de vacaciones (15 días por año completo)
            calculated_days = complete_years * 15
            
            # Actualizar los días disponibles de vacaciones
            cursor.execute('''
                UPDATE employees 
                SET vacation_days_available = ? 
                WHERE id = ?
            ''', (calculated_days, employee_id))
            
            conn.commit()
            return True
    
    def update_all_employees_vacation_days(self) -> int:
        """Actualiza los días de vacaciones de todos los empleados basándose en años completos trabajados"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Obtener todos los empleados
            cursor.execute('SELECT id, start_date FROM employees')
            employees = cursor.fetchall()
            
            updated_count = 0
            for employee_id, start_date_str in employees:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                current_date = date.today()
                
                # Calcular años completos trabajados
                years_worked = (current_date - start_date).days / 365.25
                complete_years = int(years_worked)  # Solo años completos
                
                # Calcular días de vacaciones (15 días por año completo)
                calculated_days = complete_years * 15
                
                # Actualizar los días disponibles de vacaciones
                cursor.execute('''
                    UPDATE employees 
                    SET vacation_days_available = ? 
                    WHERE id = ?
                ''', (calculated_days, employee_id))
                
                updated_count += 1
            
            conn.commit()
            return updated_count
    
    def check_and_update_anniversary_employees(self) -> list:
        """Verifica si algún empleado cumple años hoy y actualiza automáticamente sus días de vacaciones"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            current_date = date.today()
            anniversary_employees = []
            
            # Obtener todos los empleados con su última fecha de aniversario procesada
            cursor.execute('SELECT id, name, start_date, vacation_days_available, last_anniversary_processed FROM employees')
            employees = cursor.fetchall()
            
            for employee_id, name, start_date_str, current_days, last_anniversary_str in employees:
                start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                
                # Determinar la fecha base para el cálculo
                if last_anniversary_str:
                    last_anniversary = datetime.strptime(last_anniversary_str, '%Y-%m-%d').date()
                    base_date = last_anniversary
                else:
                    base_date = start_date
                
                # Calcular el próximo aniversario desde la fecha base
                years_since_base = (current_date - base_date).days / 365.25
                complete_years_since_base = int(years_since_base)
                
                # Si han pasado años completos desde la última fecha procesada
                if complete_years_since_base >= 1:
                    # Calcular la nueva fecha de aniversario
                    new_anniversary_date = base_date.replace(year=base_date.year + complete_years_since_base)
                    
                    # Verificar que la nueva fecha de aniversario no sea futura
                    if new_anniversary_date <= current_date:
                        # Calcular años completos trabajados totales
                        total_years_worked = (current_date - start_date).days / 365.25
                        complete_total_years = int(total_years_worked)
                        
                        # Calcular nuevos días de vacaciones (15 días por año completo)
                        new_days = complete_total_years * 15
                        
                        # Actualizar siempre que haya un aniversario pendiente, incluso si los días son iguales
                        # Esto es importante para mantener el registro de aniversarios actualizado
                        cursor.execute('''
                            UPDATE employees 
                            SET vacation_days_available = ?, last_anniversary_processed = ?
                            WHERE id = ?
                        ''', (new_days, new_anniversary_date.isoformat(), employee_id))
                        
                        anniversary_employees.append({
                            'id': employee_id,
                            'name': name,
                            'years_completed': complete_total_years,
                            'old_days': current_days,
                            'new_days': new_days,
                            'anniversary_date': new_anniversary_date.isoformat()
                        })
            
            conn.commit()
            return anniversary_employees
    
    def get_last_anniversary_check_date(self) -> Optional[date]:
        """Obtiene la fecha de la última verificación de aniversarios"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM system_settings WHERE key = ?', ('last_anniversary_check',))
            result = cursor.fetchone()
            
            if result:
                return datetime.strptime(result[0], '%Y-%m-%d').date()
            return None
    
    def set_last_anniversary_check_date(self, check_date: date):
        """Establece la fecha de la última verificación de aniversarios"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO system_settings (key, value) 
                VALUES (?, ?)
            ''', ('last_anniversary_check', check_date.isoformat()))
            conn.commit()
    
    def should_check_anniversaries_today(self) -> bool:
        """Verifica si se debe realizar la verificación de aniversarios hoy"""
        last_check_date = self.get_last_anniversary_check_date()
        current_date = date.today()
        
        # Si nunca se ha verificado o si la última verificación fue antes de hoy
        if last_check_date is None or last_check_date < current_date:
            return True
        return False
    
    def check_and_update_anniversary_employees_daily(self) -> list:
        """Verifica aniversarios solo una vez al día"""
        if not self.should_check_anniversaries_today():
            print("📅 DEBUG: La verificación de aniversarios ya se realizó hoy")
            return []
        
        print("🎂 DEBUG: Realizando verificación diaria de aniversarios...")
        anniversary_employees = self.check_and_update_anniversary_employees()
        
        # Marcar que se realizó la verificación hoy
        self.set_last_anniversary_check_date(date.today())
        
        return anniversary_employees
