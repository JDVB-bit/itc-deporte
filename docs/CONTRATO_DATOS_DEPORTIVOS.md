# Contrato de Datos Deportivos: Tarjetas, Sanciones y Estadísticas

> **Estado**: Propuesta — **PENDIENTE DE DECISIÓN DEL DUEÑO**
> **Fecha**: 2026-12-12
> **Versión**: 1.0

Este documento define la estructura de datos para estadísticas, control de tarjetas y sanciones.
**NO se implementa todavía**. Sirve como base para la decisión del dueño del proyecto.

---

## 1. Entidades y Tablas

### 1.1 `eventos_de_partido`
Registro granular de lo que ocurre en un enfrentamiento.

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `id` | `uuid` | PK, `default gen_random_uuid()` | Identificador único del evento |
| `enfrentamiento_id` | `text` | FK → `enfrentamientos(id)`, `on delete cascade` | Partido al que pertenece |
| `participante_id` | `text` | FK → `participantes(id)`, `on delete restrict` | Equipo protagonista |
| `miembro_id` | `text` | FK → `miembros(id)`, `on delete set null` | Jugador (opcional) |
| `tipo` | `text` | `check (tipo in ('gol','tarjeta_amarilla','tarjeta_roja','sustitucion','inicio','fin','otro'))` | Tipo de evento |
| `minuto` | `integer` | `check (minuto >= 0 and minuto <= 120)` | Minuto del partido |
| `detalle` | `jsonb` | `not null default '{}'` | Datos extra según tipo |

**RLS**: `registrador de la competicion` (misma política que `enfrentamientos`).

### 1.2 `tarjetas`
Resumen de tarjetas por participante en una competición (denormalizado para consultas rápidas).

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `participante_id` | `text` | PK, FK → `participantes(id)`, `on delete cascade` | Equipo |
| `competicion_id` | `text` | PK, FK → `competiciones(id)`, `on delete cascade` | Competición |
| `amarillas` | `integer` | `not null default 0 check (amarillas >= 0)` | Tarjetas amarillas acumuladas |
| `rojas` | `integer` | `not null default 0 check (rojas >= 0)` | Tarjetas rojas directas |
| `actualizado_en` | `timestamptz` | `not null default now()` | Última actualización |

**RLS**: `registrador de la competicion` (lectura pública, escritura registrador de la comp).

### 1.3 `sanciones`
Sanciones disciplinarias derivadas de tarjetas o decisiones administrativas.

| Columna | Tipo | Restricciones | Descripción |
|---------|------|---------------|-------------|
| `id` | `uuid` | PK, `default gen_random_uuid()` | Identificador único |
| `participante_id` | `text` | FK → `participantes(id)`, `on delete cascade` | Equipo sancionado |
| `competicion_id` | `text` | FK → `competiciones(id)`, `on delete cascade` | Competición |
| `tipo` | `text` | `check (tipo in ('acumulacion_amarillas','tarjeta_roja','conducta','otra'))` | Motivo |
| `partidos` | `integer` | `not null check (partidos >= 1)` | Partidos de suspensión |
| `cumplidos` | `integer` | `not null default 0 check (cumplidos >= 0)` | Partidos ya cumplidos |
| `origen_evento_id` | `uuid` | FK → `eventos_de_partido(id)`, `on delete set null` | Evento que la originó |
| `creada_en` | `timestamptz` | `not null default now()` | Fecha de creación |
| `resuelta_en` | `timestamptz` | | Fecha de resolución |

**RLS**: `solo admin` para insert/update/delete; `registrador de la competicion` para select.

---

## 2. Relaciones

```
competiciones (1) ──< (N) enfrentamientos
enfrentamientos (1) ──< (N) eventos_de_partido
participantes (1) ──< (N) eventos_de_partido (via participante_id)
participantes (1) ──< (N) tarjetas
participantes (1) ──< (N) sanciones
eventos_de_partido (1) ──< (0..1) sanciones (via origen_evento_id)
miembros (1) ──< (0..N) eventos_de_partido (via miembro_id)
```

---

## 3. Reglas por Deporte

### 3.1 Microfútbol
- **Tarjetas**: Amarilla / Roja (estándar FIFA/Futsal)
- **Amarilla**: Acumulación de 2 = Roja indirecta (expulsión + 1 partido sanción)
- **Roja directa**: Expulsión + sanción según gravedad (mínimo 1 partido)
- **PENDIENTE DE DECISIÓN**: ¿Cuántas amarillas para sanción automática? (¿2? ¿3? ¿5?)

### 3.2 Balonmano
- **Tarjetas**: Amarilla / Roja (estándar IHF)
- **Amarilla**: Advertencia; 3 amarillas en partidos distintos = 1 partido sanción
- **Roja directa**: Exclusión + informe + sanción según código disciplinario
- **Exclusión 2 min**: No es tarjeta, se registra en `eventos_de_partido` como `tipo='exclusion_2min'`
- **PENDIENTE DE DECISIÓN**: ¿Regla de 3 amarillas? ¿Exclusiones de 2 min cuentan?

### 3.3 Baloncesto
- **NO HAY TARJETAS** en el sentido fútbol/balonmano
- **Faltas técnicas / antideportivas / descalificantes**: Son el equivalente
- **Falta técnica**: 1 tiro libre + posesión; 2 = expulsión
- **Falta descalificante**: Expulsión + sanción automática
- **PENDIENTE DE DECISIÓN**: ¿Mapear faltas técnicas a "tarjetas"? ¿Cómo contabilizar?

### 3.4 Voleibol
- **Tarjetas**: Amarilla (advertencia) / Roja (expulsión del set) / Roja+Amarilla (expulsión del partido)
- **Amarilla**: Advertencia formal al capitán
- **Roja**: Expulsión del set en curso
- **Roja+Amarilla**: Expulsión del partido + sanción
- **PENDIENTE DE DECISIÓN**: ¿Implementar tarjetas de voleibol o solo expulsiones?

---

## 4. Impacto en `miembros`

La tabla `miembros` ya existe (jugadores de un equipo). Se usará para:

- Asociar eventos (`gol`, `tarjeta_amarilla`, `tarjeta_roja`) a un jugador concreto
- Consultar historial de tarjetas de un jugador
- Calcular sanciones por acumulación

**Cambio necesario**: Ninguno en la estructura actual. `miembro_id` en `eventos_de_partido` es opcional (FK nullable).

---

## 5. Decisiones Pendientes del Dueño

| Tema | Pregunta | Opciones |
|------|----------|----------|
| **Umbral de amarillas** | ¿Cuántas amarillas para sanción automática? | Microfútbol: 2 / 3 / 5; Balonmano: 3 / 5 |
| **Tarjetas en baloncesto** | ¿Se registran faltas técnicas como "tarjetas"? | Sí (mapear) / No (solo eventos) |
| **Tarjetas en voleibol** | ¿Implementar Amarilla/Roja/Roja+Amarilla? | Sí (estándar FIVB) / Solo expulsiones |
| **Sanciones automáticas** | ¿El sistema calcula sanciones al llegar al umbral? | Automático / Solo registro manual por admin |
| **Apelaciones** | ¿Soportar flujo de apelación de sanciones? | Sí / No (fase 2) |
| **Historial por jugador** | ¿Ver tarjetas de un jugador en todas sus competiciones? | Sí (agregado) / Solo por competición |

---

## 6. Migración SQL Propuesta (Borrador)

```sql
-- 1. Eventos de partido
create table if not exists eventos_de_partido (
    id uuid primary key default gen_random_uuid(),
    enfrentamiento_id text not null references enfrentamientos (id) on delete cascade,
    participante_id text not null references participantes (id) on delete restrict,
    miembro_id text references miembros (id) on delete set null,
    tipo text not null check (tipo in (
        'gol','tarjeta_amarilla','tarjeta_roja',
        'sustitucion','inicio','fin','exclusion_2min','otro'
    )),
    minuto integer not null check (minuto >= 0 and minuto <= 120),
    detalle jsonb not null default '{}'
);

create index if not exists eventos_por_enfrentamiento
    on eventos_de_partido (enfrentamiento_id);
create index if not exists eventos_por_participante
    on eventos_de_partido (participante_id);

-- 2. Tarjetas acumuladas
create table if not exists tarjetas (
    participante_id text not null references participantes (id) on delete cascade,
    competicion_id text not null references competiciones (id) on delete cascade,
    amarillas integer not null default 0 check (amarillas >= 0),
    rojas integer not null default 0 check (rojas >= 0),
    actualizado_en timestamptz not null default now(),
    primary key (participante_id, competicion_id)
);

-- 3. Sanciones
create table if not exists sanciones (
    id uuid primary key default gen_random_uuid(),
    participante_id text not null references participantes (id) on delete cascade,
    competicion_id text not null references competiciones (id) on delete cascade,
    tipo text not null check (tipo in (
        'acumulacion_amarillas','tarjeta_roja','conducta','otra'
    )),
    partidos integer not null check (partidos >= 1),
    cumplidos integer not null default 0 check (cumplidos >= 0),
    origen_evento_id uuid references eventos_de_partido (id) on delete set null,
    creada_en timestamptz not null default now(),
    resuelta_en timestamptz
);

create index if not exists sanciones_por_participante
    on sanciones (participante_id, competicion_id);

-- RLS
alter table eventos_de_partido enable row level security;
alter table tarjetas enable row level security;
alter table sanciones enable row level security;

-- Políticas: igual que enfrentamientos para eventos y tarjetas
-- Solo admin para sanciones (escritura), registrador para lectura
```

---

## 7. Próximos Pasos

1. **Decisión del dueño** sobre las reglas por deporte (tabla 3.x)
2. **Definir API** en capa de aplicación (`ServicioDeEventos`, `ServicioDeSanciones`)
3. **Implementar RLS** y pruebas de contrato
4. **Integrar en UI** (calendario, ficha de partido, ficha de jugador)
5. **Migrar datos** si hay histórico

---

**Firma del dueño**: _________________ **Fecha**: _________________