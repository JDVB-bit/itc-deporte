-- Forma mínima de `public.deportes` anterior a la migración: sin el CHECK del
-- catálogo. Sirve para los casos de restricciones preexistentes, datos
-- incompatibles y atomicidad.
create table public.deportes (
    id     text primary key,
    nombre text not null check (length(trim(nombre)) > 0),
    icono  text not null default ''
);

-- Tabla ajena donde se planta una restricción homónima.
create table public.otra (id text primary key);
