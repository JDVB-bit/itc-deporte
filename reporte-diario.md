# Reporte diario de commits

Este archivo se actualiza diariamente a las 00:00, hora de Colombia (America/Bogota), con los commits y archivos modificados del día anterior.
## 2026-12-14

No hubo commits ese día.
## 2026-12-15

### `1ac92a9` — feat(catalogo): cerrar el catálogo a cuatro deportes
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:54 -05
- **Archivos modificados (9):**
  - `README.md`
  - `src/itc_deporte/aplicacion/servicios/competiciones.py`
  - `src/itc_deporte/domain/reglas/catalogo.py`
  - `src/itc_deporte/ui/inicio.py`
  - `src/itc_deporte/ui/vistas.py`
  - `tests/aplicacion/test_cuadro_admin.py`
  - `tests/aplicacion/test_servicios.py`
  - `tests/ui/test_administracion.py`
  - `tests/ui/test_inicio.py`

### `5de1ac5` — chore: ignore opencode.json
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:54 -05
- **Archivos modificados (1):**
  - `.gitignore`

### `2ff6d35` — feat(ui): habilitar jugadores y cuadro por deporte
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:55 -05
- **Archivos modificados (9):**
  - `app.py`
  - `src/itc_deporte/aplicacion/permisos.py`
  - `src/itc_deporte/aplicacion/servicios/__init__.py`
  - `src/itc_deporte/aplicacion/servicios/jugadores.py`
  - `src/itc_deporte/ui/composicion.py`
  - `src/itc_deporte/ui/vistas.py`
  - `tests/ui/test_app.py`
  - `tests/ui/test_p1_mejoras.py`
  - `tests/ui/test_registrador_por_deporte.py`

### `6a30883` — feat(auth): implementar registradores por deporte
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:55 -05
- **Archivos modificados (26):**
  - `app.py`
  - `src/itc_deporte/aplicacion/permisos.py`
  - `src/itc_deporte/aplicacion/puertos.py`
  - `src/itc_deporte/aplicacion/servicios/__init__.py`
  - `src/itc_deporte/aplicacion/servicios/competiciones.py`
  - `src/itc_deporte/aplicacion/servicios/cuadro.py`
  - `src/itc_deporte/aplicacion/servicios/inscripciones.py`
  - `src/itc_deporte/aplicacion/servicios/registradores.py`
  - `src/itc_deporte/aplicacion/servicios/resultados.py`
  - `src/itc_deporte/aplicacion/servicios/sorteo.py`
  - `src/itc_deporte/infraestructura/autenticacion.py`
  - `src/itc_deporte/infraestructura/memoria.py`
  - `src/itc_deporte/infraestructura/supabase/repositorios.py`
  - `src/itc_deporte/ui/composicion.py`
  - `src/itc_deporte/ui/vistas.py`
  - `tests/aplicacion/test_cuadro_admin.py`
  - `tests/aplicacion/test_permisos.py`
  - `tests/aplicacion/test_permisos_en_servicios.py`
  - `tests/aplicacion/test_servicios.py`
  - `tests/contratos/test_repositorios.py`
  - `tests/contratos/test_rls.py`
  - `tests/contratos/test_supabase.py`
  - `tests/test_servicios_alcanzables.py`
  - `tests/ui/sistema.py`
  - `tests/ui/test_administracion.py`
  - `tests/ui/test_composicion.py`

### `c0cf049` — refactor(db): hacer idempotente el despliegue SQL
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:55 -05
- **Archivos modificados (6):**
  - `docs/MIGRACION_CATALOGO_4_DEPORTES.sql`
  - `docs/PASO_2.sql`
  - `scripts/generar_paso2.py`
  - `src/itc_deporte/infraestructura/supabase/esquema.sql`
  - `src/itc_deporte/infraestructura/supabase/permisos.sql`
  - `tests/contratos/test_catalogo_sql.py`

### `4c7e712` — test(puertos): verificar paridad de firmas
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:56 -05
- **Archivos modificados (1):**
  - `tests/contratos/test_repositorios.py`

### `6d8a1df` — ci: automatizar reporte diario de commits
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:56 -05
- **Archivos modificados (2):**
  - `.github/workflows/reporte-diario.yml`
  - `reporte-diario.md`

### `d684323` — docs(db): registrar contrato y validaciones del catalogo
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 19:38:56 -05
- **Archivos modificados (8):**
  - `docs/CONTRATO_DATOS_DEPORTIVOS.md`
  - `docs/PROJECT_STATUS.md`
  - `docs/VALIDACION_STAGING_CATALOGO.sql`
  - `tests/sql/catalogo/ejecutar.sh`
  - `tests/sql/catalogo/entorno.sql`
  - `tests/sql/catalogo/heredado.sql`
  - `tests/sql/catalogo/privilegios.sql`
  - `tests/sql/catalogo/verificar.sql`

### `bc4f652` — Merge pull request #38 from JDVB-bit/feat/fase1-contratos-db
- **Autor:** Juan Vieda
- **Fecha del commit:** 2026-12-15 21:14:03 -05
- **Archivos modificados (0):**
  - Sin archivos modificados (por ejemplo, un merge sin cambios).

### `c4e8320` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-15 21:14:27 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-16

### `76b7e1e` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-16 10:52:45 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-17

### `91871f6` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-17 06:30:35 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-18

### `b36bf81` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-18 06:01:49 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-19

### `cac9127` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-19 05:32:18 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-20

### `39c54bd` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-20 05:40:07 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-21

### `c70d900` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-21 07:46:30 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-22

### `1c6aa6b` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-22 07:29:43 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-23

### `c6ec4c3` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-23 07:04:01 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-24

### `73bf34a` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-24 07:13:20 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-25

### `e8b4f45` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-25 06:59:44 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-26

### `fabe407` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-26 06:31:03 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-27

### `59df9da` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-27 06:39:47 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-28

### `8b07320` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-28 08:59:27 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-29

### `47562e2` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-29 08:23:40 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-30

### `b63b2d3` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-30 07:38:54 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
## 2026-12-31

### `757d4a6` — docs: actualizar reporte diario de commits
- **Autor:** github-actions[bot]
- **Fecha del commit:** 2026-12-31 07:55:39 -05
- **Archivos modificados (1):**
  - `reporte-diario.md`
