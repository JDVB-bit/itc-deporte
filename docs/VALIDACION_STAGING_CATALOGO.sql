-- ============================================================================
-- ITC Deportes — Validación del catálogo cerrado de 4 deportes
-- Proyecto de pruebas: ITC Deportes - Migration Lab
-- Project Ref: wbbjgbkczfjxwbsqbezm (PostgreSQL 17.12)
-- ============================================================================
--
-- Se ejecuta en el SQL Editor del proyecto de laboratorio. No usar en staging
-- ni en producción.
--
-- El proyecto no expone `app.settings.project_ref`: el ref se comprueba con el
-- `projectRef` de la herramienta MCP, no desde SQL.
--
-- La garantía del catálogo es la restricción `deportes_catalogo_cerrado`.
-- El catálogo es estático: se gestiona exclusivamente por migraciones.
-- El repositorio `CompeticionesSupabase` ya NO hace upsert de `deportes` al
-- guardar una competición (corregido en el commit correspondiente).
-- Los contratos de `tests/contratos/` ya NO vacían la tabla `deportes`.

-- ============================================================================
-- PREVALIDACIÓN — Ejecutar ANTES de aplicar la migración
-- ============================================================================

-- 1. Tabla y estado de RLS.
SELECT
    c.relname        AS tabla,
    c.relowner::regrole AS propietario,
    c.relrowsecurity AS rls_activado,
    c.relforcerowsecurity AS rls_forzado
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relname = 'deportes';

-- 2. Datos actuales: cualquier fila que no sea uno de los cuatro oficiales
--    detiene la migración. No se borra ni se reasigna nada.
SELECT id, nombre, icono
FROM public.deportes
ORDER BY id;

SELECT id
FROM public.deportes
WHERE id IS NULL
   OR id NOT IN ('microfutbol', 'baloncesto', 'voleyball', 'balonmano');
-- Debe devolver 0 filas.

-- 3. Restricciones con el nombre administrado, en cualquier tabla.
--    La migración exige que no haya homónimas fuera de public.deportes.
SELECT
    n.nspname  AS esquema,
    c.relname  AS tabla,
    pgc.contype,
    pgc.conkey,
    pgc.convalidated,
    pg_get_constraintdef(pgc.oid) AS definicion
FROM pg_constraint pgc
LEFT JOIN pg_class c ON c.oid = pgc.conrelid
LEFT JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE pgc.conname = 'deportes_catalogo_cerrado';

-- 4. Todas las CHECK de public.deportes (incluidas las ajenas).
SELECT conname, conkey, convalidated, pg_get_constraintdef(oid) AS definicion
FROM pg_constraint
WHERE conrelid = 'public.deportes'::regclass
  AND contype = 'c'
ORDER BY conname;

-- 5. Políticas RLS actuales de public.deportes (la migración no las toca).
SELECT
    polname,
    polcmd,
    polpermissive,
    pg_get_expr(polqual, polrelid)      AS using_expr,
    pg_get_expr(polwithcheck, polrelid) AS with_check_expr
FROM pg_policy
WHERE polrelid = 'public.deportes'::regclass
ORDER BY polname;

-- 6. Privilegios efectivos actuales (incluye herencia y PUBLIC).
SELECT
    r.rolname AS rol,
    has_table_privilege(r.rolname, 'public.deportes', 'SELECT')     AS select_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'INSERT')     AS insert_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'UPDATE')     AS update_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'DELETE')     AS delete_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'TRUNCATE')   AS truncate_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'REFERENCES') AS references_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'TRIGGER')    AS trigger_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'MAINTAIN')   AS maintain_priv
FROM pg_roles r
WHERE r.rolname IN ('anon', 'authenticated', 'service_role', 'postgres')
ORDER BY r.rolname;

-- 7. Atributos de los roles relevantes.
SELECT rolname, rolsuper, rolbypassrls
FROM pg_roles
WHERE rolname IN ('anon', 'authenticated', 'service_role', 'postgres', current_user)
ORDER BY rolname;

-- 8. Competiciones que apunten a un deporte fuera del catálogo.
--    Con la clave ajena activa no debería haber ninguna.
SELECT DISTINCT c.deporte_id
FROM public.competiciones c
WHERE c.deporte_id NOT IN ('microfutbol', 'baloncesto', 'voleyball', 'balonmano');

-- 9. Grants concedidos a PUBLIC sobre la tabla (inspección de ACL).
SELECT
    (acl).grantee::regrole AS grantee,
    (acl).privilege_type   AS privilegio
FROM (
    SELECT aclexplode(relacl) AS acl
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND c.relname = 'deportes'
) s
WHERE (acl).grantee = 0; -- 0 = PUBLIC


-- ============================================================================
-- POSTVALIDACIÓN — Ejecutar DESPUÉS de aplicar la migración
-- ============================================================================

-- 1. Exactamente los cuatro deportes, sin sobrescribir nombre ni icono.
SELECT id, nombre, icono
FROM public.deportes
ORDER BY id;
-- Debe devolver exactamente 4 filas.

-- 2. Ningún identificador fuera del catálogo.
SELECT id
FROM public.deportes
WHERE id NOT IN ('microfutbol', 'baloncesto', 'voleyball', 'balonmano');
-- Debe devolver 0 filas.

-- 3. La restricción administrada: una sola, CHECK, sobre la única columna id
--    y validada. No se juzga por el texto de la definición.
SELECT
    pgc.conname,
    n.nspname AS esquema,
    c.relname AS tabla,
    pgc.contype,
    pgc.conkey,
    pgc.convalidated,
    pg_get_constraintdef(pgc.oid) AS definicion
FROM pg_constraint pgc
JOIN pg_class c ON c.oid = pgc.conrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE pgc.conname = 'deportes_catalogo_cerrado';
-- Esperado: 1 fila, contype 'c', convalidated true, conkey con la posición de id.

-- 4. Las políticas siguen siendo las de PASO_2 (la migración no las modifica).
SELECT
    polname,
    polcmd,
    polpermissive,
    pg_get_expr(polqual, polrelid)      AS using_expr,
    pg_get_expr(polwithcheck, polrelid) AS with_check_expr
FROM pg_policy
WHERE polrelid = 'public.deportes'::regclass
ORDER BY polname;
-- Esperado: "lectura publica" (r, true) y "quien crea competiciones" (*, true).

-- 5. RLS activo y no forzado.
SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relname = 'deportes';
-- Esperado: true | false

-- 6. Privilegios efectivos: la lectura pública se conserva; la escritura
--    está REVOCADA para anon, authenticated y service_role.
--    El catálogo es estático: solo migraciones (owner/postgres) escriben.
SELECT
    r.rolname AS rol,
    has_table_privilege(r.rolname, 'public.deportes', 'SELECT') AS select_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'INSERT') AS insert_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'UPDATE') AS update_priv,
    has_table_privilege(r.rolname, 'public.deportes', 'DELETE') AS delete_priv
FROM pg_roles r
WHERE r.rolname IN ('anon', 'authenticated', 'service_role', 'postgres')
ORDER BY r.rolname;
-- Esperado: SELECT=true para los cuatro.
-- INSERT/UPDATE/DELETE = false para anon, authenticated, service_role.
-- INSERT/UPDATE/DELETE = true para postgres (owner, migraciones).

-- 7. Propietario de la tabla.
SELECT c.relname, c.relowner::regrole AS propietario
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relname = 'deportes';

-- 8. Grants a PUBLIC sobre la tabla.
SELECT (acl).grantee::regrole AS grantee, (acl).privilege_type AS privilegio
FROM (
    SELECT aclexplode(relacl) AS acl
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND c.relname = 'deportes'
) s
WHERE (acl).grantee = 0;

-- 9. anon y authenticated no escriben: RLS los detiene (sin concesión)
--     Y además no tienen privilegio SQL de escritura (REVOKE ALL).
--     Ejecutar en una sesión que pueda abortar:
--
--      SET ROLE anon;
--      INSERT INTO public.deportes (id, nombre) VALUES ('futbol', 'Fútbol');
--      -- ERROR 42501: new row violates row-level security policy
--      RESET ROLE;
--
-- 10. service_role tiene BYPASSRLS pero NO tiene privilegio SQL de escritura
--     (REVOKE ALL + GRANT SELECT). Cualquier intento de INSERT/UPDATE/DELETE
--     falla con ERROR 42501 (insufficient_privilege) ANTES de llegar al CHECK.
--     Ver Test C más abajo.


-- ============================================================================
-- TEST C — Escrituras bloqueadas por falta de privilegio (Capa 1: GRANT)
-- ============================================================================
-- El catálogo es estático: solo el owner (postgres) puede modificarlo vía migraciones.
-- anon, authenticated, service_role tienen SOLO SELECT.
--
-- Pruebas (ejecutar en sesión que pueda abortar):
--
--   -- anon: bloqueado por RLS (42501) y por falta de privilegio
--   SET ROLE anon;
--   INSERT INTO public.deportes (id, nombre) VALUES ('futbol', 'Fútbol');
--   -- ERROR 42501
--   RESET ROLE;
--
--   -- authenticated: bloqueado por RLS (42501) y por falta de privilegio
--   SET ROLE authenticated;
--   INSERT INTO public.deportes (id, nombre) VALUES ('futbol', 'Fútbol');
--   -- ERROR 42501
--   RESET ROLE;
--
--   -- service_role: BYPASSRLS omite RLS, pero NO tiene privilegio INSERT
--   SET ROLE service_role;
--   INSERT INTO public.deportes (id, nombre) VALUES ('futbol', 'Fútbol');
--   -- ERROR 42501: insufficient_privilege (no CHECK, es GRANT)
--   RESET ROLE;
--
--   -- owner (postgres): TIENE todos los privilegios, puede escribir deportes VÁLIDOS
--   -- (el CHECK sigue evaluándose y bloquea IDs inválidos)
--   INSERT INTO public.deportes (id, nombre, icono) VALUES ('microfutbol', 'Microfútbol', '⚽')
--   ON CONFLICT (id) DO UPDATE SET nombre = EXCLUDED.nombre;
--   -- OK: upsert de deporte válido permitido solo para migraciones
--
-- ============================================================================
-- FIN DE VALIDACIÓN
-- ============================================================================
