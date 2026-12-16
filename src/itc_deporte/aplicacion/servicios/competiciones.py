"""Crear y consultar competiciones.

Crear una competición es armarla y darla de alta. El deporte y el sistema de
puntuación se eligen del catálogo de reglas (`domain/reglas/catalogo.py`), que
es lo que los mantiene como dato configurable.

Solo el Admin puede crear competiciones.
"""
from __future__ import annotations

from ...domain.competicion import Competicion, EstadoCompeticion
from ...domain.identidades import CompeticionId
from ...domain.reglas.catalogo import DEPORTES
from ..errores import NoEncontrado, OperacionInvalida
from ..permisos import Accion, Concesion, Identidad, Politica, Rol
from ..puertos import RepositorioDeCompeticiones, RepositorioDeConcesiones


class ServicioDeCompeticiones:
    def __init__(
        self,
        competiciones: RepositorioDeCompeticiones,
        concesiones: RepositorioDeConcesiones,
        politica: Politica,
    ) -> None:
        self._competiciones = competiciones
        self._concesiones = concesiones
        self._politica = politica

    # ── Consultas ───────────────────────────────────────────────────────────

    def listar(self) -> tuple[Competicion, ...]:
        return self._competiciones.listar()

    def obtener(self, competicion_id: CompeticionId) -> Competicion:
        competicion = self._competiciones.obtener(competicion_id)
        if competicion is None:
            raise NoEncontrado(f"No existe la competición {competicion_id!r}.")
        return competicion

    # ── Comandos ────────────────────────────────────────────────────────────

    def crear(self, actor: Identidad, competicion: Competicion) -> Competicion:
        """Da de alta una competición ya armada.

        Solo el Admin puede crear competiciones.
        """
        self._politica.exigir(actor, Accion.CREAR_COMPETICION)
        self._validar_deporte_oficial(competicion.deporte.id)
        if self._competiciones.obtener(competicion.id) is not None:
            raise OperacionInvalida(f"Ya existe la competición {competicion.id!r}.")
        self._competiciones.guardar(competicion)
        # NO se otorga concesión al creador: los registradores se asignan
        # explícitamente por deporte via ServicioDeRegistradores (solo Admin).
        return competicion

    def _validar_deporte_oficial(self, deporte_id: str) -> None:
        """Valida que el deporte pertenezca al catálogo oficial cerrado.

        No confía en la UI ni en el CHECK de PostgreSQL; valida en la capa
        de aplicación usando la misma fuente de verdad del dominio.
        """
        if deporte_id not in DEPORTES:
            permitidos = ", ".join(sorted(DEPORTES.keys()))
            raise OperacionInvalida(
                f"Deporte {deporte_id!r} no está en el catálogo oficial. "
                f"Permitidos: {permitidos}."
            )

    def cambiar_estado(
        self,
        actor: Identidad,
        competicion_id: CompeticionId,
        estado: EstadoCompeticion,
    ) -> Competicion:
        from dataclasses import replace

        self._politica.exigir(
            actor, Accion.ADMINISTRAR_COMPETICION, competicion_id
        )
        competicion = replace(self.obtener(competicion_id), estado=estado)
        self._competiciones.guardar(competicion)
        return competicion