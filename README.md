# Sistema Integral de Gestión de Clientes, Servicios y Reservas

Proyecto académico desarrollado en **Python 3** y **Tkinter**, sin motor de base de datos.  
La información operativa se administra exclusivamente mediante objetos y listas internas. Los archivos se emplean únicamente para el registro de eventos y errores.

## Funcionalidades

- Registro de clientes con encapsulación y validaciones estrictas.
- Tres servicios especializados:
  - Reserva de salas.
  - Alquiler de equipos.
  - Asesorías especializadas.
- Creación, confirmación, cancelación y procesamiento de reservas.
- Cálculo de costos con impuesto, descuento y reglas polimórficas.
- Sobrecarga declarativa con `typing.overload`.
- Sobrecarga dinámica con `functools.singledispatchmethod`.
- Excepciones personalizadas.
- Uso de `try/except`, `try/except/else`, `try/except/finally`.
- Encadenamiento de excepciones con `raise ... from`.
- Registro rotativo en `logs/software_fj.log`.
- Simulación automática de 17 operaciones válidas e inválidas.
- Interfaz gráfica construida únicamente con la biblioteca estándar Tkinter/ttk.

## Requisitos

- Python 3.10 o superior.
- Tkinter instalado. En Windows suele venir incluido con Python.
- No se requieren paquetes externos.

## Ejecución de la interfaz gráfica

Desde la carpeta raíz del proyecto:

```bash
python main.py
```

## Ejecución de la simulación en consola

```bash
python run_demo.py
```

También es posible usar:

```bash
python -m software_fj.demo
```

## Estructura

```text
software_fj_tkinter/
├── main.py
├── run_demo.py
├── README.md
├── requirements.txt
├── logs/
└── software_fj/
    ├── __init__.py
    ├── demo.py
    ├── exceptions.py
    ├── gui.py
    ├── logger_config.py
    ├── manager.py
    └── models.py
```

## Correspondencia con los requisitos académicos

### Abstracción

- `Entidad`: clase abstracta general.
- `Servicio`: clase abstracta de servicios.

### Herencia

- `ReservaSala(Servicio)`
- `AlquilerEquipo(Servicio)`
- `AsesoriaEspecializada(Servicio)`

### Polimorfismo

Cada servicio sobrescribe:

- `_calcular_subtotal()`
- `describir()`
- `validar()` cuando requiere reglas específicas.

### Encapsulación

`Cliente` y `Reserva` usan atributos privados con propiedades controladas.

### Sobrecarga

`Servicio.calcular_costo()` declara tres firmas con `typing.overload`:

1. Duración.
2. Duración e impuesto.
3. Duración, impuesto y descuento.

`GestorSistema.buscar()` usa `singledispatchmethod` y cambia su comportamiento según reciba un entero o una cadena.

### Excepciones

La aplicación incorpora una jerarquía propia de excepciones y evita que los errores controlados cierren la interfaz. Todos los eventos relevantes se registran en el archivo de log.

## Nota sobre la persistencia

Al cerrar la aplicación se eliminan los datos mantenidos en memoria, porque el ejercicio prohíbe utilizar una base de datos. El archivo de logs sí permanece, pues su única finalidad es la trazabilidad de eventos y errores.
