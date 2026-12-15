"""El panel de Registradores: quién puede cargar resultados en qué deporte.

El Admin gestiona registradores por DEPORTE (microfutbol, baloncesto, voleyball,
balonmano). Un registrador de un deporte tiene acceso a TODAS las competiciones
de ese deporte: Intercursos (todas las categorías) e Intercolegiados.

Un registrador no puede serlo de dos deportes a la vez. Otorgarle un segundo
deporte falla con un mensaje claro ("ya es registrador de X; revócalo primero"),
NO reemplaza en silencio.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..errores import NoEncontrado, OperacionInvalida
from ..permisos import Accion, Concesion, Identidad, Politica, Rol
from ..puertos import (
    Autenticador,
    RepositorioDeCompeticiones,
    RepositorioDeConcesiones,
)


@dataclass(frozen=True, slots=True)
class RegistradorConcedido:
    """Quién tiene el permiso, con el correo por el que se le reconoce.

    El panel concede por correo y listaba por id, así que enseñaba UUID crudos:
    no había manera de saber a quién se le estaba revocando el permiso. El
    correo puede faltar —un usuario borrado, una cuenta sin dirección—, y en ese
    caso queda el id, que es mejor que nada.
    """

    usuario_id: str
    email: str | None = None
    deporte_id: str | None = None

    @property
    def etiqueta(self) -> str:
        return self.email or self.usuario_id


class ServicioDeRegistradores:
    def __init__(
        self,
        competiciones: RepositorioDeCompeticiones,
        concesiones: RepositorioDeConcesiones,
        autenticador: Autenticador,
        politica: Politica,
    ) -> None:
        self._competiciones = competiciones
        self._concesiones = concesiones
        self._autenticador = autenticador
        self._politica = politica

    # ── Consultas ─────────────────────────────────────────────────────────────

    def _de_deporte(self, deporte_id: str) -> tuple[RegistradorConcedido, ...]:
        """Quién es registrador de este deporte, con su correo (interno)."""
        return tuple(
            RegistradorConcedido(
                concesion.usuario_id,
                self._correo(concesion.usuario_id),
                concesion.deporte_id,
            )
            for concesion in self._concesiones.de_deporte(deporte_id)
            if concesion.rol is Rol.REGISTRADOR
        )

    def listar_todos(self) -> dict[str, tuple[RegistradorConcedido, ...]]:
        """Todos los registradores agrupados por deporte."""
        from ...domain.reglas.catalogo import DEPORTES
        return {
            deporte_id: self._de_deporte(deporte_id)
            for deporte_id in DEPORTES.keys()
        }

    def _correo(self, usuario_id: str) -> str | None:
        identidad = self._autenticador.por_id(usuario_id)
        return identidad.email if identidad else None

    # ── Comandos (solo Admin) ─────────────────────────────────────────────────

    def otorgar_por_email(
        self, actor: Identidad, deporte_id: str, email: str
    ) -> Concesion:
        """Invita al correo si hace falta y le concede el registro por deporte."""
        self._exigir_admin(actor)
        self._validar_deporte(deporte_id)
        identidad = self._autenticador.invitar(email.strip())
        return self._otorgar(identidad.usuario_id, deporte_id)

    def otorgar_por_usuario(
        self, actor: Identidad, deporte_id: str, usuario_id: str
    ) -> Concesion:
        """Para cuando no hay correo con el que invitar."""
        self._exigir_admin(actor)
        self._validar_deporte(deporte_id)
        return self._otorgar(usuario_id, deporte_id)

    def revocar(
        self, actor: Identidad, deporte_id: str, usuario_id: str
    ) -> None:
        self._exigir_admin(actor)
        self._validar_deporte(deporte_id)
        self._concesiones.revocar(usuario_id, deporte_id)

    # ── Interno ────────────────────────────────────────────────────────────────

    def _exigir_admin(self, actor: Identidad) -> None:
        self._politica.exigir(actor, Accion.GESTIONAR_REGISTRADORES)

    def _validar_deporte(self, deporte_id: str) -> None:
        from ...domain.reglas.catalogo import DEPORTES
        if deporte_id not in DEPORTES:
            raise NoEncontrado(f"Deporte {deporte_id!r} no existe en el catálogo.")

    def _otorgar(self, usuario_id: str, deporte_id: str) -> Concesion:
        # El admin ya es global, no necesita concesión por deporte
        # (el tipo Concesion ya valida: ADMIN exige deporte_id=None)
        if usuario_id == "admin":
            raise OperacionInvalida("El administrador ya tiene alcance global; no se le otorga concesión por deporte.")
        # Comprobar regla de un solo deporte antes de delegar al repositorio
        # para dar un mensaje claro en la UI.
        existentes = [
            c for c in self._concesiones.de_usuario(usuario_id)
            if c.rol is Rol.REGISTRADOR and c.deporte_id is not None
        ]
        if existentes and existentes[0].deporte_id != deporte_id:
            raise OperacionInvalida(
                f"El usuario {usuario_id} ya es registrador de "
                f"{existentes[0].deporte_id}; revócalo primero antes de "
                f"otorgarle {deporte_id}."
            )
        concesion = Concesion(
            usuario_id=usuario_id, rol=Rol.REGISTRADOR, deporte_id=deporte_id
        )
        self._concesiones.otorgar(concesion)
        return concesion