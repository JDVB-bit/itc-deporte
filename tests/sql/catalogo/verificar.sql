-- Comprobaciones posteriores a la migración del catálogo cerrado.
-- Falla con ASSERT si el estado no es el esperado. Se puede ejecutar varias
-- veces: no cambia datos.
set plpgsql.check_asserts = on;

do $$
declare
    v_id_attnum smallint;
    v_contype   "char";
    v_conkey    smallint[];
    v_validada  boolean;
    v_total     int;
    v_deporte   text;
begin
    select a.attnum
    into v_id_attnum
    from pg_attribute a
    where a.attrelid = 'public.deportes'::regclass
      and a.attname = 'id'
      and not a.attisdropped;

    select count(*)
    into v_total
    from pg_constraint c
    where c.conrelid = 'public.deportes'::regclass
      and c.conname = 'deportes_catalogo_cerrado';

    assert v_total = 1,
        format('se esperaba exactamente una restricción deportes_catalogo_cerrado y hay %s', v_total);

    select c.contype, c.conkey, c.convalidated
    into v_contype, v_conkey, v_validada
    from pg_constraint c
    where c.conrelid = 'public.deportes'::regclass
      and c.conname = 'deportes_catalogo_cerrado';

    assert v_contype = 'c', 'deportes_catalogo_cerrado debe ser un CHECK';
    assert v_conkey = array[v_id_attnum], 'deportes_catalogo_cerrado debe afectar sólo a la columna id';
    assert v_validada, 'deportes_catalogo_cerrado debe estar validada (convalidated)';

    select count(*) into v_total from public.deportes;
    assert v_total = 4, format('se esperaban 4 deportes y hay %s', v_total);
    assert (select count(distinct id) from public.deportes) = 4,
        'los 4 identificadores almacenados deben ser distintos';

    -- Los cuatro oficiales son aceptados: actualizar cada fila reevalúa el CHECK.
    update public.deportes set id = id;

    foreach v_deporte in array array[
        'futbol', 'Futbol', 'FÚTBOL', 'microfútbol', 'Microfutbol',
        'voleybol', 'balonmano ', ' microfutbol', 'baloncesto2', ''
    ] loop
        begin
            insert into public.deportes (id, nombre) values (v_deporte, 'No oficial');
            raise exception 'FALLO: se aceptó el identificador %', quote_literal(v_deporte);
        exception when check_violation then
            null;
        end;
    end loop;

    select count(*) into v_total from public.deportes;
    assert v_total = 4, 'una inserción rechazada no debe dejar filas nuevas';
end
$$;
