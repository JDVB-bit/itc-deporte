-- Fijar UTF-8 antes de cualquier otro byte: psql en Windows negocia CP1252 y no
-- puede representar los emojis del catálogo, que están en la cabecera.
set client_encoding = 'utf8';

-- Migración: catálogo cerrado de los cuatro deportes oficiales del ITC.
--
-- Deriva de `domain/reglas/catalogo.py` (`DEPORTES`) y del CHECK que ya declaran
-- `esquema.sql` y `PASO_2.sql`. No crea tablas: aplica sobre un esquema ya
-- instalado y deja `public.deportes` restringida a estos identificadores:
--
--     microfutbol, baloncesto, voleyball, balonmano
--
-- La garantía es el CHECK, no los privilegios: se evalúa para todos los roles,
-- incluidos los dueños de la tabla y los que tienen BYPASSRLS (service_role).
--
-- Cómo se valida, sin analizar el texto de la expresión:
--   * La restricción administrada se identifica por metadatos (nombre + tabla +
--     contype + conkey), nunca con expresiones regulares sobre
--     pg_get_constraintdef.
--   * Si ya existe, se elimina y se vuelve a crear con la definición canónica.
--     Así la segunda ejecución deja exactamente lo mismo que la primera, y una
--     restricción preexistente más débil o con condiciones extra queda
--     reemplazada por la correcta.
--   * Si hay homónimas en otras tablas, o la existente en public.deportes no es
--     un CHECK de la única columna `id`, la migración se detiene sin tocar nada.
--   * Los datos se prevalidan antes de tocar la restricción: si hay
--     identificadores fuera del catálogo, se detiene y los reporta. Nunca borra
--     ni reasigna datos históricos.
--
-- Todo va en una transacción: si algo falla, el esquema queda como estaba.
--
-- No modifica GRANT ni políticas. `CompeticionesSupabase.guardar`
-- (infraestructura/supabase/repositorios.py) hace upsert de `deportes` en cada
-- guardado, y los contratos de `tests/contratos/` escriben y vacían la tabla con
-- `service_role`; retirar esos privilegios rompería a los llamadores actuales.
-- La restricción del catálogo la impone el CHECK, que ninguna política ni GRANT
-- puede saltarse.

begin;

do $$
declare
    v_relid     oid;
    v_id_attnum smallint;
    v_contype   "char";
    v_conkey    smallint[];
    v_validada  boolean;
    v_total     int;
    v_ajenas    int;
    v_fuera     text;
begin
    -- 1. Tabla y columna esperadas (resueltas por pg_class/pg_namespace).
    select c.oid
    into v_relid
    from pg_class c
    join pg_namespace n on n.oid = c.relnamespace
    where n.nspname = 'public'
      and c.relname = 'deportes'
      and c.relkind in ('r', 'p');

    if v_relid is null then
        raise exception 'No existe la tabla public.deportes (relkind r/p). La migración no aplica.';
    end if;

    select a.attnum
    into v_id_attnum
    from pg_attribute a
    where a.attrelid = v_relid
      and a.attname = 'id'
      and a.attnum > 0
      and not a.attisdropped;

    if v_id_attnum is null then
        raise exception 'public.deportes no tiene columna id. La migración no aplica.';
    end if;

    if (select a.atttypid from pg_attribute a
        where a.attrelid = v_relid and a.attnum = v_id_attnum) <> 'text'::regtype then
        raise exception 'public.deportes.id no es de tipo text; el catálogo compara texto. Revisar manualmente.';
    end if;

    -- Bloqueo exclusivo: prevalidación y ADD CONSTRAINT ven las mismas filas
    -- aunque alguien intente escribir a la vez.
    lock table public.deportes in access exclusive mode;

    -- 2. Datos existentes: nada fuera del catálogo. Se detiene sin borrar nada.
    -- coalesce: string_agg descarta NULL y el aviso quedaría vacío en ese caso.
    select string_agg(distinct coalesce(d.id, '<NULL>'), ', ')
    into v_fuera
    from public.deportes d
    where d.id is null
       or d.id not in ('microfutbol', 'baloncesto', 'voleyball', 'balonmano');

    if v_fuera is not null then
        raise exception 'public.deportes tiene identificadores fuera del catálogo: %. Corregirlos antes de migrar; esta migración no los borra ni los reasigna.', v_fuera;
    end if;

    -- 3. Homónimas fuera de public.deportes: son ajenas y no se tocan.
    select count(*)
    into v_ajenas
    from pg_constraint c
    where c.conname = 'deportes_catalogo_cerrado'
      and c.conrelid <> v_relid;

    if v_ajenas > 0 then
        raise exception 'Hay % restricciones llamadas deportes_catalogo_cerrado fuera de public.deportes. Revisar manualmente.', v_ajenas;
    end if;

    select count(*)
    into v_total
    from pg_constraint c
    where c.conname = 'deportes_catalogo_cerrado'
      and c.conrelid = v_relid;

    if v_total > 1 then
        raise exception 'public.deportes tiene % restricciones llamadas deportes_catalogo_cerrado; debe haber como máximo una.', v_total;
    end if;

    -- 4. La existente, si la hay, debe ser un CHECK de la única columna id.
    if v_total = 1 then
        select c.contype, c.conkey, c.convalidated
        into v_contype, v_conkey, v_validada
        from pg_constraint c
        where c.conname = 'deportes_catalogo_cerrado'
          and c.conrelid = v_relid;

        if v_contype <> 'c' then
            raise exception 'deportes_catalogo_cerrado existe en public.deportes pero no es un CHECK (contype = %). Revisar manualmente.', v_contype;
        end if;

        if v_conkey is distinct from array[v_id_attnum] then
            raise exception 'deportes_catalogo_cerrado afecta a otras columnas (conkey = %) y no solo a id. Revisar manualmente.', v_conkey;
        end if;

        -- Se descarta la definición anterior (valida o NOT VALID, más laxa o
        -- con condiciones extra) y se instala la canónica.
        execute 'alter table public.deportes drop constraint deportes_catalogo_cerrado';
    end if;

    -- 5. Instalación canónica.
    execute $ddl$
        alter table public.deportes
        add constraint deportes_catalogo_cerrado
        check (id in ('microfutbol', 'baloncesto', 'voleyball', 'balonmano'))
    $ddl$;

    -- 6. Estado final por metadatos.
    select count(*)
    into v_total
    from pg_constraint c
    where c.conname = 'deportes_catalogo_cerrado'
      and c.conrelid = v_relid;

    if v_total <> 1 then
        raise exception 'Tras crear la restricción se esperaba 1 y hay % llamadas deportes_catalogo_cerrado.', v_total;
    end if;

    select c.contype, c.conkey, c.convalidated
    into v_contype, v_conkey, v_validada
    from pg_constraint c
    where c.conname = 'deportes_catalogo_cerrado'
      and c.conrelid = v_relid;

    if v_contype <> 'c'
        or v_conkey is distinct from array[v_id_attnum]
        or not v_validada then
        raise exception 'Estado final inesperado de deportes_catalogo_cerrado (contype = %, conkey = %, validada = %).', v_contype, v_conkey, v_validada;
    end if;
end
$$;

-- 7. Los cuatro deportes oficiales existen. No se sobrescribe nombre ni icono.
insert into public.deportes (id, nombre, icono) values
    ('microfutbol', 'Microfútbol', '⚽'),
    ('baloncesto',  'Baloncesto',  '🏀'),
    ('voleyball',   'Voleibol',    '🏐'),
    ('balonmano',   'Balonmano',   '🤾')
on conflict (id) do nothing;

-- 8. Estado final de los datos: exactamente los cuatro identificadores.
do $$
declare
    v_total int;
begin
    select count(*) into v_total from public.deportes;

    if v_total <> 4 then
        raise exception 'Se esperaban 4 deportes y hay %. Revisar la tabla antes de continuar.', v_total;
    end if;

    if exists (
        select 1 from public.deportes
        where id is null
           or id not in ('microfutbol', 'baloncesto', 'voleyball', 'balonmano')
    ) then
        raise exception 'Quedaron identificadores fuera del catálogo en public.deportes.';
    end if;
end
$$;

commit;
