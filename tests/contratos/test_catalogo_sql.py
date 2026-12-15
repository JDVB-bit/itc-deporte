"""Prueba de coherencia entre el catálogo del dominio y la semilla SQL.

El catálogo en `domain/reglas/catalogo.py` y la semilla en `esquema.sql` /
`docs/MIGRACION_CATALOGO_4_DEPORTES.sql` deben ser idénticos: mismos ids,
mismos nombres. Cualquier divergencia rompe la aplicación en producción.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from itc_deporte.domain.reglas.catalogo import DEPORTES


def _deportes_desde_migracion() -> dict[str, str]:
    """Extrae los deportes de la migración SQL canónica."""
    ruta = Path(__file__).resolve().parents[2] / "docs" / "MIGRACION_CATALOGO_4_DEPORTES.sql"
    contenido = ruta.read_text(encoding="utf-8")

    # Busca el bloque INSERT con los cuatro deportes
    # Formato: ('id', 'nombre', 'icono'),
    patron = re.compile(r"\('([^']+)',\s*'([^']+)',\s*'[^']*'\)")
    coincidencias = patron.findall(contenido)

    if not coincidencias:
        pytest.fail(f"No se encontró el INSERT de deportes en {ruta}")

    return {id_: nombre for id_, nombre in coincidencias}


def _deportes_desde_esquema() -> dict[str, str]:
    """Extrae los deportes del CHECK constraint en esquema.sql."""
    ruta = Path(__file__).resolve().parents[2] / "src" / "itc_deporte" / "infraestructura" / "supabase" / "esquema.sql"
    contenido = ruta.read_text(encoding="utf-8")

    # Busca: check (id in ('microfutbol','baloncesto','voleyball','balonmano'))
    match = re.search(r"check\s*\(\s*id\s+in\s*\(([^)]+)\)\s*\)", contenido, re.IGNORECASE)
    if not match:
        pytest.fail(f"No se encontró el CHECK del catálogo en {ruta}")

    ids = [id_.strip().strip("'") for id_ in match.group(1).split(",")]
    # Los nombres no están en el CHECK, solo los ids
    return {id_: DEPORTES[id_].nombre for id_ in ids if id_ in DEPORTES}


class TestCatalogoCoherencia:
    """El catálogo del dominio y la semilla SQL deben ser idénticos."""

    def test_mismos_ids(self):
        """Los ids en el dominio y en la migración SQL coinciden."""
        dominio = set(DEPORTES.keys())
        migracion = set(_deportes_desde_migracion().keys())

        assert dominio == migracion, (
            f"Divergencia de ids:\n"
            f"  Dominio: {sorted(dominio)}\n"
            f"  Migración: {sorted(migracion)}\n"
            f"  Solo en dominio: {sorted(dominio - migracion)}\n"
            f"  Solo en migración: {sorted(migracion - dominio)}"
        )

    def test_mismos_nombres(self):
        """Los nombres en el dominio y en la migración SQL coinciden."""
        migracion = _deportes_desde_migracion()

        for id_, nombre_migracion in migracion.items():
            nombre_dominio = DEPORTES[id_].nombre
            assert nombre_dominio == nombre_migracion, (
                f"Nombre distinto para {id_!r}:\n"
                f"  Dominio: {nombre_dominio!r}\n"
                f"  Migración: {nombre_migracion!r}"
            )

    def test_esquema_check_coincide(self):
        """El CHECK de esquema.sql tiene exactamente los mismos ids."""
        esquema = _deportes_desde_esquema()
        dominio = set(DEPORTES.keys())

        assert set(esquema.keys()) == dominio, (
            f"El CHECK de esquema.sql no coincide con el catálogo:\n"
            f"  Dominio: {sorted(dominio)}\n"
            f"  Esquema: {sorted(esquema.keys())}"
        )