use biblioteca_dw;

-- 1. cuantos registros hay en fact_prestamos
select count(*) as total_fact_prestamos from fact_prestamos;

-- 2. cuantos registros hay en etl_errores
select count(*) as total_etl_errores from etl_errores;

-- 3. que errores fueron registrados
select * from etl_errores;

-- 4. cual fue el ultimo estado registrado en etl_log
select * from etl_log order by fecha_ejecucion desc limit 1;

-- 5. total de multas por carrera
select c.carrera, sum(f.total_multa) as total_multa from fact_prestamos f
join dim_carrera c on c.id_carrera = f.id_carrera
group by c.carrera
order by total_multa desc;

-- 6. total de multas por categoria de libro
select l.categoria, sum(f.total_multa) as total_multa
from fact_prestamos f
join dim_libro l on l.id_libro = f.id_libro
group by l.categoria
order by total_multa desc;

-- 7. promedio de dias de prestamo por sede
select s.sede, avg(f.dias_prestamo) as promedio_dias_prestamo
from fact_prestamos f
join dim_sede s on s.id_sede = f.id_sede
group by s.sede
order by promedio_dias_prestamo desc;

-- 8. los 5 libros con mayor total de multa
select l.libro, l.categoria, sum(f.total_multa) as total_multa
from fact_prestamos f
join dim_libro l on l.id_libro = f.id_libro
group by l.libro, l.categoria
order by total_multa desc
limit 5;

-- 9. prestamos detallados: fecha, alumno, carrera, libro, categoria, sede y total de multa
select fe.fecha, a.alumno, c.carrera, l.libro, l.categoria, s.sede, f.total_multa
from fact_prestamos f
join dim_fecha fe on fe.id_fecha = f.id_fecha
join dim_alumno a on a.id_alumno = f.id_alumno
join dim_carrera c on c.id_carrera = f.id_carrera
join dim_libro l on l.id_libro = f.id_libro
join dim_sede s on s.id_sede = f.id_sede
order by fe.fecha;

-- 10. conteo de prestamos por sede
select s.sede, count(*) as total_prestamos
from fact_prestamos f
join dim_sede s on s.id_sede = f.id_sede
group by s.sede
order by total_prestamos desc;