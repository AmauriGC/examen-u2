import mysql.connector
import pandas as pd
from datetime import datetime

print("Intentando conectar a la base de datos")

host = "localhost"
port = "3306"
user = "root"
password = "cristian"
database = "biblioteca_dw"

conexion = mysql.connector.connect(
    host = host,
    port = port,
    user = user,
    password = password,
    database = database
)

print("Conexión a la base de datos correctamente")

cursor = conexion.cursor()

dim_alumno = "create table if not exists dim_alumno (id_alumno int primary key auto_increment not null, alumno varchar(100) not null unique);"
dim_carrera = "create table if not exists dim_carrera (id_carrera int primary key auto_increment not null, carrera varchar(50) not null unique);"
dim_libro = "create table if not exists dim_libro (id_libro int primary key auto_increment not null, libro varchar(150) not null unique, categoria varchar(80) not null);"
dim_sede = "create table if not exists dim_sede (id_sede int primary key auto_increment not null, sede varchar(100) not null unique);"
dim_fecha = "create table if not exists dim_fecha (id_fecha int primary key not null, fecha date not null unique, anio int not null, mes int not null, dia int not null);"
fact_prestamos = "create table if not exists fact_prestamos (id_prestamo int primary key not null, id_fecha int not null, id_alumno int not null, id_carrera int not null, id_libro int not null, id_sede int not null, dias_prestamo int not null, multa_diaria decimal(10,2) not null, total_multa decimal(10,2) not null, foreign key (id_fecha) references dim_fecha (id_fecha), foreign key (id_alumno) references dim_alumno (id_alumno), foreign key (id_carrera) references dim_carrera (id_carrera), foreign key (id_libro) references dim_libro (id_libro), foreign key (id_sede) references dim_sede (id_sede));"
etl_errores = "create table if not exists etl_errores (id_error int primary key auto_increment not null, fecha_error datetime not null, archivo_origen varchar(150) not null, fila_csv int not null, id_registro int null, descripcion_error varchar(255) not null, datos_originales text not null);"
etl_log = "create table if not exists etl_log (id_log int primary key auto_increment not null, fecha_ejecucion datetime not null, archivo_origen varchar(150) not null, filas_leidas int not null, filas_cargadas int not null, filas_rechazadas int not null, estado varchar(30) not null);"

print("Creando tablas")
cursor.execute(dim_alumno)
print("tabla alumno creada")

cursor.execute(dim_carrera)
print("tabla carrera creada")

cursor.execute(dim_libro)
print("tabla libro creada")

cursor.execute(dim_sede)
print("tabla sede creada")

cursor.execute(dim_fecha)
print("tabla fecha creada")

cursor.execute(fact_prestamos)
print("tabla fact_prestamos creada")

cursor.execute(etl_errores)
print("tabla etl_errores creada")

cursor.execute(etl_log)
print("tabla etl_log creada")

conexion.commit()
print("tablas creadas correctamente")

print("Limpiando tablas")
limpiar_fact_prestamos = "delete from fact_prestamos"
limpiar_dim_alumno = "delete from dim_alumno"
limpiar_dim_carrera = "delete from dim_carrera"
limpiar_dim_libro = "delete from dim_libro"
limpiar_dim_sede = "delete from dim_sede"
limpiar_dim_fecha = "delete from dim_fecha"
limpiar_etl_errores = "delete from etl_errores"

cursor.execute(limpiar_fact_prestamos)
cursor.execute(limpiar_dim_alumno)
cursor.execute(limpiar_dim_carrera)
cursor.execute(limpiar_dim_libro)
cursor.execute(limpiar_dim_sede)
cursor.execute(limpiar_dim_fecha)
cursor.execute(limpiar_etl_errores)

print("Leyendo csv")
archivo = "../data/prestamos_biblioteca_100.csv"
df = pd.read_csv(archivo)

print(df.head())
print(df.columns)

print("Estandarizando nombres de columnas")
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

print("Quitando espacios de columnas de texto")
df["alumno"] = df["alumno"].astype(str).str.strip()
df["carrera"] = df["carrera"].astype(str).str.strip()
df["libro"] = df["libro"].astype(str).str.strip()
df["categoria"] = df["categoria"].astype(str).str.strip()
df["sede"] = df["sede"].astype(str).str.strip()

print("Convirtiendo tipos de datos")
df["fecha_prestamo"] = pd.to_datetime(df["fecha_prestamo"], errors="coerce")
df["id_prestamo"] = pd.to_numeric(df["id_prestamo"], errors="coerce")
df["dias_prestamo"] = pd.to_numeric(df["dias_prestamo"], errors="coerce")
df["multa_diaria"] = pd.to_numeric(df["multa_diaria"], errors="coerce")
df["total_multa"] = pd.to_numeric(df["total_multa"], errors="coerce")

print("Contando datos vacios y duplicados")
print(df.isnull().sum())
print(df.duplicated().sum())

filas_leidas = len(df)
print(f"Filas leidas: {filas_leidas}")

columnas_obligatorias = ["id_prestamo", "fecha_prestamo", "alumno", "carrera", "libro", "categoria", "dias_prestamo", "multa_diaria", "sede", "total_multa"]

print("Validando registros")
ids_vistos = set()
filas_validas_lista = []
filas_errores_lista = []
fecha_error = datetime.now()

for idx, fila in df.iterrows():
    fila_csv = idx + 2
    datos_originales = str(fila.to_dict())

    if fila[columnas_obligatorias].isnull().any():
        id_prestamo = int(fila["id_prestamo"]) if pd.notna(fila["id_prestamo"]) else None
        filas_errores_lista.append((fecha_error, archivo, fila_csv, id_prestamo, "Datos obligatorios vacios", datos_originales))
        continue

    id_prestamo = int(fila["id_prestamo"])

    total_calculado = round(float(fila["dias_prestamo"]) * float(fila["multa_diaria"]), 2)
    total_csv = round(float(fila["total_multa"]), 2)
    if total_csv != total_calculado:
        filas_errores_lista.append((fecha_error, archivo, fila_csv, id_prestamo, f"total_multa incorrecto ({total_csv} != {total_calculado})", datos_originales))
        continue

    if id_prestamo in ids_vistos:
        filas_errores_lista.append((fecha_error, archivo, fila_csv, id_prestamo, "id_prestamo duplicado", datos_originales))
        continue

    ids_vistos.add(id_prestamo)
    filas_validas_lista.append(fila)

df_validos = pd.DataFrame(filas_validas_lista).reset_index(drop=True)
filas_validas = len(df_validos)
filas_rechazadas = len(filas_errores_lista)

print("Filas validas:")
print(filas_validas)

print("Filas rechazadas:")
print(filas_rechazadas)

alumnos_unicos = df_validos["alumno"].drop_duplicates()
print("Alumnos unicos", alumnos_unicos)

carreras_unicas = df_validos["carrera"].drop_duplicates()
print("Carreras unicas", carreras_unicas)

libros_unicos_categorias = df_validos[["libro", "categoria"]].drop_duplicates()
print("Libros unicos con su categoria", libros_unicos_categorias)

sedes_unicas = df_validos["sede"].drop_duplicates()
print("Sedes unicas", sedes_unicas)

fechas_unicas = df_validos[["fecha_prestamo"]].drop_duplicates().copy()
fechas_unicas["anio"] = fechas_unicas["fecha_prestamo"].dt.year
fechas_unicas["mes"] = fechas_unicas["fecha_prestamo"].dt.month
fechas_unicas["dia"] = fechas_unicas["fecha_prestamo"].dt.day
fechas_unicas["id_fecha"] = fechas_unicas["anio"] * 10000 + fechas_unicas["mes"] * 100 + fechas_unicas["dia"]
print("Fechas unicas", fechas_unicas)

print("Datos limpios")
print(df_validos)

print("Vaciando datos en la base de datos")

insertar_alumnos = "insert into dim_alumno (alumno) values (%s)"
insertar_carreras = "insert into dim_carrera (carrera) values (%s)"
insertar_libros = "insert into dim_libro (libro, categoria) values (%s, %s)"
insertar_sedes = "insert into dim_sede (sede) values (%s)"
insertar_fechas = "insert into dim_fecha (fecha, anio, mes, dia, id_fecha) values (%s, %s, %s, %s, %s)"
insertar_prestamos = "insert into fact_prestamos (id_prestamo, id_fecha, id_alumno, id_carrera, id_libro, id_sede, dias_prestamo, multa_diaria, total_multa) values (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
insertar_error = "insert into etl_errores (fecha_error, archivo_origen, fila_csv, id_registro, descripcion_error, datos_originales) values (%s, %s, %s, %s, %s, %s)"
insertar_log = "insert into etl_log (fecha_ejecucion, archivo_origen, filas_leidas, filas_cargadas, filas_rechazadas, estado) values (%s, %s, %s, %s, %s, %s)"

ver_alumnos = "select * from dim_alumno"
ver_carreras = "select * from dim_carrera"
ver_libros = "select * from dim_libro"
ver_sedes = "select * from dim_sede"
ver_fechas = "select * from dim_fecha"
ver_fact_prestamos = "select * from fact_prestamos"
ver_etl_errores = "select * from etl_errores"
ver_etl_log = "select * from etl_log"

lista_alumnos = [(a,) for a in alumnos_unicos]
lista_carreras = [(c,) for c in carreras_unicas]
lista_libros = list(libros_unicos_categorias.itertuples(index=False, name=None))
lista_sedes = [(s,) for s in sedes_unicas]
lista_fechas = [(f.fecha_prestamo.date(), int(f.anio), int(f.mes), int(f.dia), int(f.id_fecha)) for f in fechas_unicas.itertuples(index=False)]

print("Insertando alumnos")
cursor.executemany(insertar_alumnos, lista_alumnos)
cursor.execute(ver_alumnos)
alumnos_registrados = cursor.fetchall()
print("Alumnos registrados", alumnos_registrados)

print("Insertando carreras")
cursor.executemany(insertar_carreras, lista_carreras)
cursor.execute(ver_carreras)
carreras_registradas = cursor.fetchall()
print("Carreras registradas", carreras_registradas)

print("Insertando libros")
cursor.executemany(insertar_libros, lista_libros)
cursor.execute(ver_libros)
libros_registrados = cursor.fetchall()
print("Libros registrados", libros_registrados)

print("Insertando sedes")
cursor.executemany(insertar_sedes, lista_sedes)
cursor.execute(ver_sedes)
sedes_registradas = cursor.fetchall()
print("Sedes registradas", sedes_registradas)

print("Insertando fechas")
cursor.executemany(insertar_fechas, lista_fechas)
cursor.execute(ver_fechas)
fechas_registradas = cursor.fetchall()
print("Fechas registradas", fechas_registradas)

datos_alumnos = {alumno: id_a for id_a, alumno in alumnos_registrados}
datos_carreras = {carrera: id_c for id_c, carrera in carreras_registradas}
datos_libros = {libro: id_l for id_l, libro, categoria in libros_registrados}
datos_sedes = {sede: id_s for id_s, sede in sedes_registradas}
datos_fechas = {fecha: id_f for id_f, fecha, anio, mes, dia in fechas_registradas}

print("Insertando la tabla de prestamos")
lista_prestamos = []
for _, fila in df_validos.iterrows():
    id_fecha = int(fila["fecha_prestamo"].year * 10000 + fila["fecha_prestamo"].month * 100 + fila["fecha_prestamo"].day)
    id_alumno = datos_alumnos[fila["alumno"]]
    id_carrera = datos_carreras[fila["carrera"]]
    id_libro = datos_libros[fila["libro"]]
    id_sede = datos_sedes[fila["sede"]]
    id_prestamo = int(fila["id_prestamo"])
    dias_prestamo = int(fila["dias_prestamo"])
    multa_diaria = float(fila["multa_diaria"])
    total_multa = float(fila["total_multa"])
    lista_prestamos.append((id_prestamo, id_fecha, id_alumno, id_carrera, id_libro, id_sede, dias_prestamo, multa_diaria, total_multa))

cursor.executemany(insertar_prestamos, lista_prestamos)
cursor.execute(ver_fact_prestamos)
prestamos_registrados = cursor.fetchall()
print("Prestamos registrados", prestamos_registrados)

print("Insertando errores en etl_errores")
cursor.executemany(insertar_error, filas_errores_lista)
cursor.execute(ver_etl_errores)
errores_registrados = cursor.fetchall()
print("Errores registrados", errores_registrados)

estado = "FINALIZADO_CON_ERRORES" if filas_rechazadas > 0 else "FINALIZADO"
fecha_ejecucion = datetime.now()
print("Insertando resumen en etl_log")
cursor.execute(insertar_log, (fecha_ejecucion, archivo, filas_leidas, filas_validas, filas_rechazadas, estado))
cursor.execute(ver_etl_log)
log_registrado = cursor.fetchall()
print("Log registrado", log_registrado)

conexion.commit()
print("Listooooo")

conexion.close()

print("Generando reporte de ejecucion")
alumno_examen = "Cristian Amauri Gonzaga Castañeda"
grupo_examen = "9A"
reporte = open("../evidencias/reporte_ejecucion.txt", "w", encoding="utf-8")
reporte.write("REPORTE DE EJECUCION - ETL PRESTAMOS BIBLIOTECA\n")
reporte.write("=" * 55 + "\n")
reporte.write(f"Nombre del alumno: {alumno_examen}\n")
reporte.write(f"Grupo: {grupo_examen}\n")
reporte.write(f"Fecha y hora de ejecucion: {fecha_ejecucion.strftime('%Y-%m-%d %H:%M:%S')}\n")
reporte.write(f"Archivo procesado: {archivo}\n")
reporte.write(f"Filas leidas: {filas_leidas}\n")
reporte.write(f"Filas cargadas: {filas_validas}\n")
reporte.write(f"Filas rechazadas: {filas_rechazadas}\n")
reporte.write(f"Estado final: {estado}\n")
reporte.write("\nErrores detectados:\n")
if filas_errores_lista:
    for error in filas_errores_lista:
        reporte.write(f"  - id_prestamo {error[3]}: {error[4]}\n")
else:
    reporte.write("  (ninguno)\n")
reporte.close()
print("Reporte generado en evidencias/reporte_ejecucion.txt")
