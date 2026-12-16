"""Gestionar jugadores (miembros) de los equipos.

El registrador de un deporte puede agregar y retirar jugadores de los equipos
inscritos en competiciones de su deporte.

Reglas:
- Nombre no vacío.
- Dorsal ≥ 0 (opcional).
- ASUNCIÓN: no se permite dorsal repetido dentro del mismo equipo.
- Competición FINALIZADA: rechaza.
"""
from __future__ import annotations

from ...domain.identidades import CompeticionId, ParticipanteId
from ...domain.participante import Miembro, Participante
from ..errores import NoEncontrado, OperacionInvalida
from ..permisos import Accion, Identidad, Politica
from ..puertos import (
    RepositorioDeCompeticiones,
    RepositorioDeParticipantes,
)


class ServicioDeJugadores:
    def __init__(
        self,
        competiciones: RepositorioDeCompeticiones,
        participantes: RepositorioDeParticipantes,
        politica: Politica,
    ) -> None:
        self._competiciones = competiciones
        self._participantes = participantes
        self._politica = politica

    def agregar(
        self,
        actor: Identidad,
        participante_id: ParticipanteId,
        nombre: str,
        dorsal: int | None = None,
    ) -> Miembro:
        """Agrega un jugador a un equipo."""
        participante = self._participantes.obtener(participante_id)
        if participante is None:
            raise NoEncontrado(f"No existe el participante {participante_id!r}.")

        competicion = self._competiciones.obtener(participante.competicion_id)
        if competicion is None:
            raise NoEncontrado(f"No existe la competición {participante.competicion_id!r}.")

        if competicion.estado.name == "FINALIZADA":
            raise OperacionInvalida(
                f"La competición {competicion.nombre!r} ya terminó."
            )

        # Verificar permiso: el registrador debe ser del deporte de la competición
        deporte_id = self._competiciones.deporte_de(competicion.id)
        if deporte_id is None:
            raise OperacionInvalida("No se pudo resolver el deporte de la competición.")

        self._politica.exigir(actor, Accion.GESTIONAR_JUGADORES, deporte_id=deporte_id)

        limpio = nombre.strip()
        if not limpio:
            raise OperacionInvalida("El nombre del jugador no puede estar vacío.")

        if dorsal is not None and dorsal < 0:
            raise OperacionInvalida("El dorsal no puede ser negativo.")

        # Verificar dorsal único en el equipo
        for m in participante.miembros:
            if m.dorsal == dorsal:
                raise OperacionInvalida(
                    f"El dorsal {dorsal} ya está en uso en este equipo."
                )

        miembro = Miembro(
            id=f"{participante_id}:jugador-{len(participante.miembros) + 1}",
            nombre=limpio,
            dorsal=dorsal,
        )
        participante = Participante(
            id=participante.id,
            nombre=participante.nombre,
            competicion_id=participante.competicion_id,
            division_id=participante.division_id,
            miembros=participante.miembros + (miembro,),
        )
        self._participantes.guardar(participante)
        return miembro

    def retirar(
        self,
        actor: Identidad,
        participante_id: ParticipanteId,
        miembro_id: str,
    ) -> None:
        """Retira un jugador de un equipo."""
        participante = self._participantes.obtener(participante_id)
        if participante is None:
            raise NoEncontrado(f"No existe el participante {participante_id!r}.")

        competicion = self._competiciones.obtener(participante.competicion_id)
        if competicion is None:
            raise NoEncontrado(f"No existe la competición {participante.competicion_id!r}.")

        if competicion.estado.name == "FINALIZADA":
            raise OperacionInvalida(
                f"La competición {competicion.nombre!r} ya terminó."
            )

        deporte_id = self._competiciones.deporte_de(competicion.id)
        if deporte_id is None:
            raise OperacionInvalida("No se pudo resolver el deporte de la competición.")

        self._politica.exigir(actor, Accion.GESTIONAR_JUGADORES, deporte_id=deporte_id)

        if not any(m.id == miembro_id for m in participante.miembros):
            raise NoEncontrado(f"No existe el miembro {miembro_id!r} en este equipo.")

        nuevos_miembros = tuple(m for m in participante.miembros if m.id != miembro_id)
        participante = Participante(
            id=participante.id,
            nombre=participante.nombre,
            competicion_id=participante.competicion_id,
            division_id=participante.division_id,
            miembros=nuevos_miembros,
        )
        self._participantes.guardar(participante)