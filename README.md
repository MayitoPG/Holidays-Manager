# Gestor de Vacaciones

Aplicación de escritorio para la gestión de vacaciones de empleados desarrollada con Python y PySide6.

## Características

- **Gestión de Empleados**: Registro de empleados con nombre, cargo y fecha de inicio
- **Calendario Interactivo**: Visualización de vacaciones en un calendario con colores
- **Validación de Conflictos**: Evita solapamiento de vacaciones entre empleados
- **Cálculo Automático**: Resta automáticamente los días planificados del total disponible
- **Elegibilidad**: Los empleados deben tener al menos 1 año en la empresa para tomar vacaciones
- **Base de Datos Local**: Almacenamiento en SQLite para persistencia de datos

## Requisitos del Sistema

- Python 3.8 o superior
- PySide6

## Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   git clone <url-del-repositorio>
   cd vacation_manager
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación**
   ```bash
   python main.py
   ```

## Estructura del Proyecto

```
vacation_manager/
├── main.py                  # Ventana principal de la aplicación
├── requirements.txt          # Dependencias del proyecto
├── README.md               # Este archivo
├── backend/
│   ├── db_access.py         # Conexión y operaciones de base de datos SQLite
│   └── vacation_logic.py    # Lógica de negocio para vacaciones
├── models/
│   └── employee.py          # Clases Employee y Vacation
├── ui/
│   └── calendar_view.py     # Widgets de interfaz de usuario
└── data/
    └── database.db          # Base de datos SQLite (se crea automáticamente)
```

## Uso de la Aplicación

### 1. Gestión de Empleados

En la pestaña "Gestión de Empleados" puedes:

- **Agregar Empleados**: Click en "Agregar Empleado" y completar el formulario
- **Ver Empleados**: Lista de todos los empleados registrados
- **Editar Empleados**: Seleccionar un empleado y click en "Editar Empleado"
- **Eliminar Empleados**: Seleccionar un empleado y click en "Eliminar Empleado"

### 2. Calendario de Vacaciones

En la pestaña "Calendario de Vacaciones":

1. **Seleccionar Empleado**: Elegir un empleado del combo desplegable
2. **Seleccionar Fechas**: 
   - Click en el calendario para seleccionar fecha de inicio
   - Click nuevamente para seleccionar fecha de fin
   - O usar los controles de fecha manualmente
3. **Crear Vacaciones**: Click en "Crear Vacaciones" si la solicitud es válida

### 3. Lista de Vacaciones

En la pestaña "Lista de Vacaciones" puedes ver todas las vacaciones registradas.

## Reglas de Negocio

### Elegibilidad para Vacaciones
- Los empleados deben tener al menos 1 año en la empresa
- Cada empleado tiene 10 días de vacaciones por año por defecto

### Validaciones
- No se pueden solicitar vacaciones en fechas pasadas
- No puede haber solapamiento de vacaciones entre empleados
- El empleado debe tener suficientes días disponibles
- Solo se cuentan días laborables (excluye fines de semana)

### Cálculo de Días
- Se calculan automáticamente los días laborables entre las fechas seleccionadas
- Se excluyen fines de semana del cálculo
- Los días se restan automáticamente del total disponible del empleado

## Características Técnicas

### Base de Datos
- **SQLite**: Base de datos local sin configuración adicional
- **Tablas**: 
  - `employees`: Información de empleados
  - `vacations`: Períodos de vacaciones

### Interfaz de Usuario
- **PySide6**: Framework moderno para aplicaciones de escritorio
- **Calendario Interactivo**: QCalendarWidget con colores para vacaciones
- **Validación en Tiempo Real**: Feedback inmediato sobre la validez de las solicitudes

### Arquitectura
- **MVC Pattern**: Separación clara entre modelo, vista y controlador
- **Modular**: Código organizado en módulos reutilizables
- **Extensible**: Fácil de extender con nuevas funcionalidades

## Funcionalidades Futuras

La aplicación está diseñada para ser extensible. Algunas funcionalidades que se podrían agregar:

- Exportación de reportes en PDF/Excel
- Filtrado por departamentos
- Interfaz multilingüe
- Notificaciones de vacaciones próximas
- Gestión de días festivos
- Aprobación de solicitudes por supervisores

## Solución de Problemas

### Error de Importación de PySide6
```bash
pip install PySide6
```

### Error de Base de Datos
- La base de datos se crea automáticamente en `data/database.db`
- Si hay problemas, eliminar el archivo y reiniciar la aplicación

### Problemas de Permisos
- Asegurarse de que el directorio `data/` tenga permisos de escritura

## Contribución

Para contribuir al proyecto:

1. Fork el repositorio
2. Crear una rama para tu feature
3. Hacer commit de tus cambios
4. Crear un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT.

## Contacto

Para preguntas o soporte, crear un issue en el repositorio del proyecto. 