# ITC Deportes — Project Status

> Documento central de seguimiento del proyecto.
> Actualizar después de cada fase o cambio importante.

## 1. Estado general

- Estado: **Fase de base de datos COMPLETADA**.
- Aplicación actual: Streamlit.
- Migración objetivo: React + FastAPI.
- Base de datos: Supabase / PostgreSQL 17.12 (Migration Lab verificado).
- Rama principal: main.

## 2. Arquitectura

### Actual
- Python
- Streamlit
- Supabase
- PostgreSQL
- Supabase Auth

### Objetivo
- Frontend: React + Vite + TypeScript + Tailwind CSS.
- Backend: Python + FastAPI + Pydantic.
- Base de datos: Supabase + PostgreSQL.
- Autenticación: Supabase Auth.
- Frontend hosting: Cloudflare Pages.
- Backend hosting: Render.

## 3. Fases de migración

| Fase | Estado |
|---|---|
| Auditoría del sistema actual | **Completada** (Issue #15) |
| Preparación del backend | Pendiente |
| Desarrollo del frontend | Pendiente |
| Integración frontend-backend | Pendiente |
| Pruebas de regresión | Pendiente |
| Despliegue | Pendiente |
| Retiro de Streamlit | Pendiente |

## 4. Funcionalidades

Registrar cada funcionalidad con uno de estos estados:
- Pendiente.
- En desarrollo.
- Implementada.
- Probada.
- Desplegada.

### Base de datos (COMPLETADA)
- ✅ Esquema base (`PASO_2.sql`) — 11 tablas, 24 políticas RLS, 33 CHECK, 19 índices, 25+ FK
- ✅ Catálogo cerrado de 4 deportes — `deportes_catalogo_cerrado` aplicado e idempotente
- ✅ RLS y privilegios efectivos verificados — lectura pública, escritura bloqueada por REVOKE ALL + GRANT SELECT + RLS + CHECK
- ✅ `service_role` sin privilegios de escritura (BYPASSRLS no permite escribir sin GRANT)
- ✅ Repositorio Supabase corregido — no escribe en `deportes` (catálogo estático)
- ✅ Tests de contrato actualizados — no vacían `deportes`
- ✅ Suite completa: 917 passed, 73 skipped

## 5. Pruebas

- Última ejecución: 2026-12-11 (Migration Lab + local PG 17.6)
- Pruebas aprobadas: 917 (Python) + 26 (SQL casos A–H)
- Pruebas fallidas: 0
- Pruebas omitidas: 73 (requieren credenciales Supabase / fixtures específicos)
- Problemas encontrados: 0 críticos

## 6. Decisiones técnicas

Registrar aquí las decisiones aprobadas, su justificación y fecha.

- 2026-12-11 — Catálogo cerrado de cuatro deportes: la garantía es el CHECK
  `deportes_catalogo_cerrado` sobre `public.deportes.id`. La migración identifica la
  restricción por metadatos (nombre + tabla + contype + conkey), no por regex.
  Drop + recreate canónico garantiza idempotencia. Prevalidación bajo
  `ACCESS EXCLUSIVE` evita escrituras concurrentes. Transacción atómica.
  El repositorio `CompeticionesSupabase.guardar` ya NO hace upsert
  en `deportes`; el catálogo es estático y se gestiona solo por migraciones.

- 2026-12-11 — Seguridad de `public.deportes`: `REVOKE ALL` + `GRANT SELECT`
  para `anon`, `authenticated`, `service_role`. El owner (`postgres`) conserva
  todos los privilegios para migraciones. Capas de protección:
  1. GRANT: `service_role` sin INSERT/UPDATE/DELETE (BYPASSRLS no salta GRANT).
  2. RLS: `anon`/`authenticated` bloqueados por política "quien crea competiciones".
  3. CHECK: `deportes_catalogo_cerrado` valida IDs para todos los roles (incluye owner).

## 7. Problemas conocidos

Registrar errores pendientes, limitaciones y tareas de mantenimiento.

- Los tests marcados `supabase` requieren credenciales configuradas y se omiten en CI local.
- La validación completa en staging/producción queda pendiente de autorización expresa.

## 8. Últimos cambios

| Fecha | Cambio | Responsable | Referencia |
|---|---|---|---|
| 2026-12-11 | Migración del catálogo cerrado reescrita, aplicada y verificada en Migration Lab (PG 17.12); idempotencia comprobada; repo y tests corregidos | OpenCode | Issues #15, #17, #18, #19, #20 |
| 2026-12-11 | Seguridad `public.deportes`: REVOKE ALL + GRANT SELECT para anon/authenticated/service_role; owner conserva ALL; verificado en Migration Lab | OpenCode | Issues #18, #19, #20 |

## 9. Próximos objetivos

1. Preparar backend FastAPI (contratos, repositorios, casos de uso).
2. Configurar aplicación React + Vite + TypeScript + Tailwind.
3. Integrar frontend con API y sesión Supabase Auth.

---

**Regla:** No marcar una funcionalidad como terminada sin evidencia de implementación y pruebas.