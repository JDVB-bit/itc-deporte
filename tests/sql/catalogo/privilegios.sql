-- Privilegios efectivos y capas de bloqueo sobre public.deportes.
--
-- En este entorno se han concedido los privilegios por defecto de Supabase
-- (ALL a anon, authenticated y service_role). Lo que se comprueba es que:
--   1. la migración no retira la lectura pública;
--   2. anon y authenticated no escriben (RLS, sin concesión);
--   3. service_role escribiendo con BYPASSRLS sigue sin poder salirse del
--      catálogo: el CHECK se evalúa siempre y ningún privilegio lo salta.
set plpgsql.check_asserts = on;

do $$
begin
    assert has_table_privilege('anon', 'public.deportes', 'SELECT'),
        'anon debe conservar la lectura pública';
    assert has_table_privilege('authenticated', 'public.deportes', 'SELECT'),
        'authenticated debe conservar la lectura pública';
    assert has_table_privilege('service_role', 'public.deportes', 'SELECT'),
        'service_role debe conservar la lectura';
    assert (select rolbypassrls from pg_roles where rolname = 'service_role'),
        'este entorno debe tener service_role con BYPASSRLS, como Supabase';
end
$$;

-- service_role: privilegios de escritura y BYPASSRLS; aun así el CHECK decide.
set role service_role;
do $$
begin
    begin
        insert into public.deportes (id, nombre) values ('futbol', 'Fútbol');
        raise exception 'FALLO: service_role insertó un deporte fuera del catálogo';
    exception when check_violation then
        null;
    end;

    -- Y sí puede escribir los oficiales (la aplicación hace upsert del suyo).
    insert into public.deportes (id, nombre, icono)
    values ('microfutbol', 'Microfútbol', '⚽')
    on conflict (id) do update set nombre = excluded.nombre;
end
$$;
reset role;

-- anon: sin concesión, RLS lo detiene antes del CHECK.
set role anon;
do $$
begin
    begin
        insert into public.deportes (id, nombre) values ('futbol', 'Fútbol');
        raise exception 'FALLO: anon insertó en public.deportes';
    exception when insufficient_privilege then
        null;
    end;
end
$$;
reset role;

-- authenticated con un JWT sin concesión: igual, RLS lo detiene.
set request.jwt.claim.sub = '00000000-0000-0000-0000-000000000001';
set role authenticated;
do $$
begin
    begin
        insert into public.deportes (id, nombre) values ('futbol', 'Fútbol');
        raise exception 'FALLO: authenticated insertó en public.deportes';
    exception when insufficient_privilege then
        null;
    end;
end
$$;
reset role;
