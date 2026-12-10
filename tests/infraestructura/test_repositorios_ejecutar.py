"""El adaptador de Supabase no deja que un `APIError` cruce sin traducir.

Un fallo de PostgREST —una política RLS, una restricción de la base— llegaba a
Streamlit como traza y tumbaba la página entera. `_Base._ejecutar` lo convierte
en `ErrorDeInfraestructura`, que la interfaz ya sabe mostrar como aviso.

El último test es el guardia del guardia: si una consulta nueva llamara a
`.execute()` por su cuenta, quedaría fuera de la traducción en silencio.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest
from postgrest.exceptions import APIError

from itc_deporte.aplicacion.errores import ErrorDeInfraestructura
from itc_deporte.infraestructura.supabase.repositorios import (
    CompeticionesSupabase,
)

MODULO = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "itc_deporte"
    / "infraestructura"
    / "supabase"
    / "repositorios.py"
)


class _ConsultaQueFalla:
    def select(self, *_args, **_kwargs):
        return self

    def eq(self, *_args, **_kwargs):
        return self

    def execute(self):
        raise APIError(
            {
                "message": "new row violates row-level security policy",
                "code": "42501",
                "details": "RLS",
                "hint": None,
            }
        )


class _ClienteQueFalla:
    def table(self, _nombre):
        return _ConsultaQueFalla()


class _ConsultaQueResponde:
    def select(self, *_args, **_kwargs):
        return self

    def eq(self, *_args, **_kwargs):
        return self

    def execute(self):
        return type("Respuesta", (), {"data": []})()


class _ClienteQueResponde:
    def table(self, _nombre):
        return _ConsultaQueResponde()


class TestTraduccionDeErrores:
    def test_un_fallo_de_postgrest_se_traduce(self):
        with pytest.raises(ErrorDeInfraestructura, match="Supabase rechazó"):
            CompeticionesSupabase(_ClienteQueFalla()).obtener("c1")

    def test_el_detalle_del_error_se_conserva(self):
        with pytest.raises(ErrorDeInfraestructura, match="RLS"):
            CompeticionesSupabase(_ClienteQueFalla()).obtener("c1")

    def test_una_consulta_correcta_no_cambia(self):
        assert CompeticionesSupabase(_ClienteQueResponde()).obtener("c1") is None


class TestTodasLasConsultasPasanPorElGuardia:
    def test_solo_se_ejecuta_dentro_de_ejecutar(self):
        arbol = ast.parse(MODULO.read_text(encoding="utf-8"))
        llamadas = [
            nodo
            for nodo in ast.walk(arbol)
            if isinstance(nodo, ast.Call)
            and isinstance(nodo.func, ast.Attribute)
            and nodo.func.attr == "execute"
        ]
        assert len(llamadas) == 1, (
            "Solo `_Base._ejecutar` debe llamar a `.execute()`; "
            f"hay {len(llamadas)} llamadas y las demás se saltan la traducción."
        )
