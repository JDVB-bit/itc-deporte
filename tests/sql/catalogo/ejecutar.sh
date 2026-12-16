#!/usr/bin/env bash
# Pruebas de docs/MIGRACION_CATALOGO_4_DEPORTES.sql en un PostgreSQL 17 aislado.
#
# Requisitos: `psql` en el PATH y un clúster desechable al que conectarse como
# superusuario. Ejemplo:
#
#   PGHOST=localhost PGPORT=55432 PGUSER=postgres \
#       bash tests/sql/catalogo/ejecutar.sh
#
# Crea y reutiliza bases `catalogo_*`. No ejecutar contra Supabase ni contra
# ningún clúster con datos reales: el script borra y recrea esas bases.
set -u

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/../../.." && pwd)"
MIGRACION="$RAIZ/docs/MIGRACION_CATALOGO_4_DEPORTES.sql"
PASO2="$RAIZ/docs/PASO_2.sql"

export PGCLIENTENCODING=UTF8
export PGOPTIONS='-c plpgsql.check_asserts=on -c client_min_messages=warning'
PSQL=(psql -X -q -v ON_ERROR_STOP=1)

fallos=0
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

ok()  { printf '  ok    %s\n' "$*"; }
mal() { printf '  FALLO %s\n' "$*"; fallos=$((fallos + 1)); }

sql() { "${PSQL[@]}" -d "$1" -c "$2"; }

nueva_bd() {
    sql postgres "drop database if exists $1" >/dev/null
    sql postgres "create database $1" >/dev/null
}

ejecutar() { "${PSQL[@]}" -d "$1" -f "$2"; }

aplicar() {
    if "${PSQL[@]}" -d "$1" -f "$MIGRACION" >/dev/null 2>"$tmp"; then
        ok "migración aplicada en $1"
    else
        mal "la migración falló en $1: $(grep -m1 ERROR "$tmp")"
    fi
}

aplicar_debe_fallar() {
    if "${PSQL[@]}" -d "$1" -f "$MIGRACION" >/dev/null 2>"$tmp"; then
        mal "la migración debía fallar en $1 y no falló"
    elif grep -q -- "$2" "$tmp"; then
        ok "falla como se espera en $1: $(grep -m1 ERROR "$tmp")"
    else
        mal "falló por otro motivo en $1: $(grep -m1 ERROR "$tmp")"
    fi
}

comprobar() {
    if "${PSQL[@]}" -d "$1" -f "$2" >/dev/null 2>"$tmp"; then
        ok "$3"
    else
        mal "$3: $(grep -m1 ERROR "$tmp")"
    fi
}

afirmar() { # (bd, condición SQL, descripción)
    local valor
    valor="$("${PSQL[@]}" -d "$1" -tAc "select coalesce(($2), false)")"
    if [ "$valor" = "t" ]; then
        ok "$3"
    else
        mal "$3"
    fi
}

echo "== Versión del servidor =="
version="$("${PSQL[@]}" -d postgres -tAc 'show server_version_num')"
echo "  $(sql postgres 'select version()' | head -1)"
if [ "$version" -ge 170000 ] && [ "$version" -lt 180000 ]; then
    ok "PostgreSQL 17"
else
    mal "se requiere PostgreSQL 17; el servidor es $version"
fi

echo "== Casos A-D: instalación, catálogo válido, rechazo e idempotencia =="
nueva_bd catalogo_abcd
ejecutar catalogo_abcd "$AQUI/entorno.sql" >/dev/null
ejecutar catalogo_abcd "$PASO2" >/dev/null
aplicar catalogo_abcd
comprobar catalogo_abcd "$AQUI/verificar.sql" "catálogo correcto tras la primera ejecución"
aplicar catalogo_abcd
comprobar catalogo_abcd "$AQUI/verificar.sql" "la segunda ejecución deja exactamente el mismo estado"

echo "== Caso E: restricciones preexistentes =="
nueva_bd catalogo_e
ejecutar catalogo_e "$AQUI/entorno.sql" >/dev/null
ejecutar catalogo_e "$AQUI/heredado.sql" >/dev/null
OFICIALES="'microfutbol','baloncesto','voleyball','balonmano'"

# E1: ya existe una restricción correcta con el nombre administrado.
sql catalogo_e "alter table public.deportes add constraint deportes_catalogo_cerrado check (id in ($OFICIALES))" >/dev/null
aplicar catalogo_e
comprobar catalogo_e "$AQUI/verificar.sql" "E1: restricción correcta preexistente"

# E2: existe una más laxa; la migración la reemplaza por la canónica.
sql catalogo_e "alter table public.deportes drop constraint deportes_catalogo_cerrado" >/dev/null
sql catalogo_e "alter table public.deportes add constraint deportes_catalogo_cerrado check (id in ($OFICIALES,'futbol'))" >/dev/null
aplicar catalogo_e
comprobar catalogo_e "$AQUI/verificar.sql" "E2: restricción demasiado laxa reemplazada"

# E3: afecta a más de una columna; no es la administrada y debe detenerse.
sql catalogo_e "alter table public.deportes drop constraint deportes_catalogo_cerrado" >/dev/null
sql catalogo_e "alter table public.deportes add constraint deportes_catalogo_cerrado check (id in ($OFICIALES) and length(trim(nombre)) > 0)" >/dev/null
aplicar_debe_fallar catalogo_e "otras columnas"
afirmar catalogo_e "exists (select 1 from pg_constraint where conname = 'deportes_catalogo_cerrado' and conrelid = 'public.deportes'::regclass)" \
    "E3: la restricción preexistente sigue intacta"
sql catalogo_e "alter table public.deportes drop constraint deportes_catalogo_cerrado" >/dev/null

# E4: correcta pero NOT VALID; queda validada.
sql catalogo_e "alter table public.deportes add constraint deportes_catalogo_cerrado check (id in ($OFICIALES)) not valid" >/dev/null
afirmar catalogo_e "not (select convalidated from pg_constraint where conname = 'deportes_catalogo_cerrado' and conrelid = 'public.deportes'::regclass)" \
    "E4: la restricción de partida no está validada"
aplicar catalogo_e
comprobar catalogo_e "$AQUI/verificar.sql" "E4: restricción NOT VALID reemplazada por una validada"

# E5: homónima en otra tabla; no se toca nada.
sql catalogo_e "alter table public.otra add constraint deportes_catalogo_cerrado check (id <> '')" >/dev/null
aplicar_debe_fallar catalogo_e "fuera de public.deportes"
afirmar catalogo_e "exists (select 1 from pg_constraint where conname = 'deportes_catalogo_cerrado' and conrelid = 'public.otra'::regclass)" \
    "E5: la restricción homónima ajena sigue intacta"
sql catalogo_e "alter table public.otra drop constraint deportes_catalogo_cerrado" >/dev/null

# E6: una restricción ajena en la misma tabla sobrevive.
afirmar catalogo_e "exists (select 1 from pg_constraint where conname = 'deportes_nombre_check' and conrelid = 'public.deportes'::regclass)" \
    "E6: la restricción ajena de nombre no se elimina"

echo "== Caso F: datos históricos incompatibles =="
nueva_bd catalogo_f
ejecutar catalogo_f "$AQUI/entorno.sql" >/dev/null
ejecutar catalogo_f "$AQUI/heredado.sql" >/dev/null
sql catalogo_f "insert into public.deportes (id, nombre) values ('microfutbol','Microfutbol'), ('futbol','Futbol')" >/dev/null
aplicar_debe_fallar catalogo_f "fuera del catálogo"
afirmar catalogo_f "select count(*) = 2 from public.deportes" "F: no se borró ninguna fila"
afirmar catalogo_f "exists (select 1 from public.deportes where id = 'futbol')" "F: el dato incompatible sigue ahí"
afirmar catalogo_f "not exists (select 1 from pg_constraint where conname = 'deportes_catalogo_cerrado' and conrelid = 'public.deportes'::regclass)" \
    "F: no quedó una restricción a medio instalar"

echo "== Caso G: privilegios efectivos =="
nueva_bd catalogo_g
ejecutar catalogo_g "$AQUI/entorno.sql" >/dev/null
ejecutar catalogo_g "$PASO2" >/dev/null
sql catalogo_g "grant usage on schema public to anon, authenticated, service_role" >/dev/null
sql catalogo_g "grant all privileges on table public.deportes to anon, authenticated, service_role" >/dev/null
aplicar catalogo_g
comprobar catalogo_g "$AQUI/privilegios.sql" "G: lectura pública, RLS y CHECK para anon, authenticated y service_role"

echo "== Caso H: atomicidad =="
nueva_bd catalogo_h
ejecutar catalogo_h "$AQUI/entorno.sql" >/dev/null
# Sin columnas nombre/icono: el seed falla después del DDL y la transacción debe revertirlo.
sql catalogo_h "create table public.deportes (id text primary key)" >/dev/null
aplicar_debe_fallar catalogo_h "nombre"
afirmar catalogo_h "not exists (select 1 from pg_constraint where conname = 'deportes_catalogo_cerrado' and conrelid = 'public.deportes'::regclass)" \
    "H: el CHECK creado antes del fallo se revirtió"
afirmar catalogo_h "select count(*) = 0 from public.deportes" "H: la tabla quedó como estaba"

echo
if [ "$fallos" -eq 0 ]; then
    echo "TODO OK"
    exit 0
fi
echo "$fallos comprobación(es) fallida(s)"
exit 1
