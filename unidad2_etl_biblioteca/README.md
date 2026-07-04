# Unidad 2 - ETL Prestamos de Biblioteca

Proyecto de ETL (Extract, Transform, Load) que procesa un dataset de prestamos de biblioteca, valida sus registros y carga los datos correctos en un mini Data Warehouse en MySQL.

## 1. Objetivo del proyecto

Leer el dataset `prestamos_biblioteca_100.csv`, limpiar tipos de datos y texto, validar cada registro (duplicados de `id_prestamo` y consistencia de `total_multa`), cargar los registros validos a un mini Data Warehouse (dimensiones + tabla de hechos), registrar los registros rechazados en `etl_errores`, guardar un resumen de cada ejecucion en `etl_log`, y generar evidencias (`reporte_ejecucion.txt`) de la corrida.

Flujo: `dataset CSV -> limpieza basica -> validacion -> ETL -> mini Data Warehouse -> consultas -> evidencias`.

## 2. Requisitos para ejecutarlo

- Python 3.10+
- MySQL Server corriendo en `localhost`
- Librerias: `pandas`, `mysql-connector-python`

## 3. Como crear la base de datos

Crear la base de datos vacia antes de correr el script (el script crea las tablas, pero no la base de datos):

```sql
CREATE DATABASE IF NOT EXISTS biblioteca_dw;
```

Puedes ejecutarlo desde MySQL Workbench, DataGrip o la terminal:

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS biblioteca_dw;"
```

## 4. Como instalar librerias

```bash
pip install pandas mysql-connector-python
```

## 5. Como ejecutar el script

El script debe ejecutarse desde la raiz del proyecto (`unidad2_etl_biblioteca/`):

```bash
cd unidad2_etl_biblioteca
python scripts/etl_biblioteca.py
```

Por defecto el script se conecta con:

- host: `localhost`
- puerto: `3306`
- usuario: `root`
- password: `root`
- base de datos: `biblioteca_dw`

Estos valores se pueden sobreescribir con variables de entorno (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`) sin modificar el codigo.

El script puede ejecutarse mas de una vez sin duplicar datos: antes de cada carga limpia `fact_prestamos`, las dimensiones y `etl_errores`; la tabla `etl_log` conserva el historial de todas las ejecuciones.

## 6. Resultado esperado

```
Filas leidas: 100
Filas cargadas: 98
Filas rechazadas: 2
Estado: FINALIZADO_CON_ERRORES
```

- `fact_prestamos` queda con 98 registros.
- `etl_errores` queda con 2 registros:
  - `id_prestamo 5099`: `total_multa` incorrecto (no coincide con `dias_prestamo * multa_diaria`).
  - `id_prestamo 5002`: `id_prestamo` duplicado (se conserva la primera aparicion y se rechaza la segunda).

El script genera automaticamente `evidencias/reporte_ejecucion.txt` con el resumen de cada ejecucion.

## 7. Estructura del repositorio

```
unidad2_etl_biblioteca/
|-- data/
|   |-- prestamos_biblioteca_100.csv
|-- scripts/
|   |-- etl_biblioteca.py
|-- sql/
|   |-- consultas_verificacion.sql
|-- evidencias/
|   |-- evidencias_unidad2.pdf
|   |-- reporte_ejecucion.txt
|-- README.md
```

## 8. Consultas de verificacion

El archivo `sql/consultas_verificacion.sql` contiene las 10 consultas para verificar la carga: conteos de `fact_prestamos` y `etl_errores`, detalle de errores, ultimo estado de `etl_log`, totales de multa por carrera y categoria, promedio de dias de prestamo por sede, top 5 libros con mayor multa, detalle de prestamos y conteo de prestamos por sede.