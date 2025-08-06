from datetime import datetime, date
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Employee:
    """Modelo de datos para un empleado"""
    id: Optional[int]
    name: str
    position: str
    start_date: date
    vacation_days_available: int = 15
    initials: Optional[str] = None
    last_anniversary_processed: Optional[date] = None
    
    @property
    def days_available(self) -> int:
        return self.vacation_days_available
    
    def get_display_name(self) -> str:
        """Retorna el nombre para mostrar en la interfaz"""
        if self.initials:
            return self.initials
        else:
            # Generar iniciales a partir del nombre si no están almacenadas
            name_parts = self.name.split()
            if len(name_parts) >= 2:
                return name_parts[0][0] + name_parts[1][0]
            else:
                return self.name[:2]
    
    def to_dict(self) -> dict:
        """Convierte el empleado a diccionario"""
        return {
            'id': self.id,
            'name': self.name,
            'position': self.position,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'vacation_days_available': self.vacation_days_available,
            'initials': self.initials,
            'last_anniversary_processed': self.last_anniversary_processed.isoformat() if self.last_anniversary_processed else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Employee':
        """Crea un empleado desde un diccionario"""
        # Manejar vacation_days_available
        vacation_days = data.get('vacation_days_available')
        if vacation_days is None:
            vacation_days = 15
        else:
            if isinstance(vacation_days, str):
                try:
                    vacation_days = int(vacation_days)
                except ValueError:
                    vacation_days = 15
            else:
                vacation_days = int(vacation_days)
        
        # Manejar start_date
        start_date_str = data.get('start_date')
        start_date = None
        if start_date_str:
            try:
                start_date = date.fromisoformat(start_date_str)
            except ValueError:
                start_date = date.today()
        
        # Manejar last_anniversary_processed
        last_anniversary_str = data.get('last_anniversary_processed')
        last_anniversary = None
        if last_anniversary_str:
            try:
                last_anniversary = date.fromisoformat(last_anniversary_str)
            except ValueError:
                last_anniversary = start_date
        
        return cls(
            id=data.get('id'),
            name=data['name'],
            position=data['position'],
            start_date=start_date,
            vacation_days_available=vacation_days,
            initials=data.get('initials'),
            last_anniversary_processed=last_anniversary
        )


@dataclass
class Vacation:
    """Modelo de datos para un período de vacaciones"""
    id: Optional[int]
    employee_id: int
    start_date: date
    end_date: date
    days_count: int
    status: str = "approved"
    
    def to_dict(self) -> dict:
        """Convierte la vacación a diccionario"""
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'days_count': self.days_count,
            'status': self.status
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Vacation':
        """Crea una vacación desde un diccionario"""
        return cls(
            id=data.get('id'),
            employee_id=data['employee_id'],
            start_date=date.fromisoformat(data['start_date']),
            end_date=date.fromisoformat(data['end_date']),
            days_count=data['days_count'],
            status=data.get('status', 'approved')
        )
