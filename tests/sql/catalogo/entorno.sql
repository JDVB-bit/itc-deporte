-- Entorno mínimo para reproducir PASO_2.sql fuera de Supabase.
--
-- Sólo para bases de prueba desechables: crea el esquema `auth` que el esquema
-- base referencia y los roles de Supabase. No se aplica a ningún proyecto real.
create schema if not exists auth;

create table if not exists auth.users (id uuid primary key);

-- Simula el JWT: auth.uid() lee `request.jwt.claim.sub`, que en Supabase pone
-- PostgREST. Sin esa variable devuelve NULL, como una petición anónima.
create or replace function auth.uid() returns uuid
    language sql stable as $$
    select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid
$$;

do $$
begin
    if not exists (select 1 from pg_roles where rolname = 'anon') then
        create role anon nologin;
    end if;
    if not exists (select 1 from pg_roles where rolname = 'authenticated') then
        create role authenticated nologin;
    end if;
    if not exists (select 1 from pg_roles where rolname = 'service_role') then
        create role service_role nologin bypassrls;
    end if;
end
$$;
