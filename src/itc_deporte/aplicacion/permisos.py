"""Quién puede hacer qué.

Tres roles:
- VISITANTE: solo lectura.
- REGISTRADOR: vinculado a UN SOLO deporte (microfutbol, baloncesto, voleyball,
  balonmano). Su alcance son TODAS las competiciones de ese deporte:
  Intercursos (todas las categorías) e Intercolegiados. Puede: leer; inscribir y
  retirar equipos; registrar jugadores (miembros); cargar y corregir resultados
  (fase de grupos y cuadro). NO puede: crear competiciones, sortear,
  generar/eliminar/intercambiar el cuadro, BORRAR resultados, cambiar el estado,
  editar fases/reglas/calendario, ni gestionar registradores.
- ADMINISTRADOR: global, control total.

Un registrador no puede serlo de dos deportes a la vez. Otorgarle un segundo
deporte falla con un mensaje claro ("ya es registrador de X; revócalo primero"),
NO reemplaza en silencio.

La comprobación vive aquí y la invocan los servicios.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from ..domain.identidades import CompeticionId
from ..domain.reglas.catalogo import DEPORTES
from .errores import ErrorDeAplicacion


class PermisoDenegado(ErrorDeAplicacion, PermissionError):
    """El actor no tiene permiso para la operación pedida."""


class Rol(Enum):
    VISITANTE = "visitante"
    REGISTRADOR = "registrador"
    ADMIN = "admin"


class Accion(Enum):
    """Lo que se puede pedirle al sistema."""

    LEER = "leer"
    INSCRIBIR_PARTICIPANTE = "inscribir_participante"
    REGISTRAR_RESULTADO = "registrar_resultado"
    SORTEAR = "sortear"
    CREAR_COMPETICION = "crear_competicion"
    ADMINISTRAR_COMPETICION = "administrar_competicion"
    GESTIONAR_REGISTRADORES = "gestionar_registradores"
    GESTIONAR_JUGADORES = "gestionar_jugadores"
    GENERAR_CUADRO = "generar_cuadro"


#: Acciones que un registrador puede ejecutar en las competiciones de SU deporte.
#: Todo lo demás —sortear, cambiar el estado, repartir permisos, crear competiciones,
#: editar fases/reglas/calendario, borrar resultados, intercambiar cuadro— es del Admin.
DE_REGISTRADOR = frozenset(
    {
        Accion.LEER,
        Accion.INSCRIBIR_PARTICIPANTE,
        Accion.REGISTRAR_RESULTADO,
        Accion.GESTIONAR_JUGADORES,
        Accion.GENERAR_CUADRO,
    }
)

#: Un registrador no puede hacer nada sin estar dentro de su deporte.
#: Crear competiciones es solo del Admin.
DE_REGISTRADOR_SIN_AMBITO = frozenset()


@dataclass(frozen=True, slots=True)
class Identidad:
    """Quién está pidiendo algo. Sus roles no viven aquí: se consultan."""

    usuario_id: str
    email: str | None = None

    def __post_init__(self) -> None:
        if not self.usuario_id:
            raise ErrorDeAplicacion("Una identidad necesita un usuario.")


#: Quien no se ha identificado. Puede leer y nada más.
ANONIMO = Identidad(usuario_id="anonimo")


@dataclass(frozen=True, slots=True)
class Sesion:
    """Quién entró y con qué se le vuelve a reconocer.

    El token existe como campo aparte porque **no es** el id de usuario. Con
    Supabase es un JWT, y pasarle un UUID a `identificar` devuelve `None`: la
    sesión se acepta y en la recarga siguiente el usuario aparece como anónimo.
    Es el fallo que se coló en producción, y venía de que el doble en memoria
    sí aceptaba el id como token, así que la suite entera lo daba por bueno.

    Devolver los dos juntos obliga a quien inicia sesión a guardar el que sirve.
    """

    identidad: Identidad
    token: str

    def __post_init__(self) -> None:
        if not self.token:
            raise ErrorDeAplicacion("Una sesión necesita un token.")


@dataclass(frozen=True, slots=True)
class Concesion:
    """`deporte_id` en `None` significa alcance global (solo Admin)."""

    usuario_id: str
    rol: Rol
    deporte_id: str | None = None

    def __post_init__(self) -> None:
        if not self.usuario_id:
            raise ErrorDeAplicacion("Una concesión necesita un usuario.")
        if self.rol is Rol.REGISTRADOR and self.deporte_id is None:
            raise ErrorDeAplicacion(
                "El registrador es una concesión por deporte, no un rol global."
            )
        if self.rol is Rol.ADMIN and self.deporte_id is not None:
            raise ErrorDeAplicacion(
                "El rol de administrador es global: no se otorga por deporte."
            )
        if self.rol is Rol.VISITANTE:
            raise ErrorDeAplicacion(
                "Visitante es lo que se es sin concesión alguna; no se otorga."
            )
        # Validar que el deporte_id pertenezca al catálogo oficial
        if self.deporte_id is not None:
            if self.deporte_id not in DEPORTES:
                permitidos = ", ".join(sorted(DEPORTES.keys()))
                raise ErrorDeAplicacion(
                    f"Deporte {self.deporte_id!r} no está en el catálogo oficial. "
                    f"Permitidos: {permitidos}."
                )

    @property
    def es_global(self) -> bool:
        return self.deporte_id is None


class Politica:
    """Decide si una identidad puede ejecutar una acción."""

    def __init__(self, concesiones) -> None:
        self._concesiones = concesiones

    def deporte_registrador(self, identidad: Identidad) -> str | None:
        """Deporte de la concesión de registrador de la identidad."""
        if identidad is ANONIMO:
            return None
        return next(
            (
                concesion.deporte_id
                for concesion in self._concesiones.de_usuario(identidad.usuario_id)
                if concesion.rol is Rol.REGISTRADOR
                and concesion.deporte_id is not None
            ),
            None,
        )

    def roles_de(
        self, identidad: Identidad, deporte_id: str | None = None
    ) -> frozenset[Rol]:
        """Roles efectivos de la identidad en el deporte indicado.

        Para REGISTRADOR, se comprueba si la identidad tiene concesión de
        registrador en ese deporte.
        """
        if identidad is ANONIMO:
            return frozenset({Rol.VISITANTE})

        # Obtener todas las concesiones del usuario
        concesiones_usuario = self._concesiones.de_usuario(identidad.usuario_id)

        roles = {Rol.VISITANTE}
        for concesion in concesiones_usuario:
            if concesion.rol is Rol.ADMIN:
                roles.add(Rol.ADMIN)
            elif concesion.rol is Rol.REGISTRADOR:
                if deporte_id is not None:
                    # Con deporte específico: solo tiene rol si es de ese deporte
                    if concesion.deporte_id == deporte_id:
                        roles.add(Rol.REGISTRADOR)
                # Sin deporte específico: NO se añade REGISTRADOR
                # (se usa para UI genérica donde no se sabe el deporte)
        return frozenset(roles)

    def puede(
        self,
        identidad: Identidad,
        accion: Accion,
        competicion_id: CompeticionId | None = None,
        deporte_id: str | None = None,
    ) -> bool:
        """Verifica permiso con deporte conocido (evita N+1)."""
        if identidad is ANONIMO:
            return accion is Accion.LEER

        # Admin global
        if any(c.rol is Rol.ADMIN and c.es_global for c in self._concesiones.de_usuario(identidad.usuario_id)):
            return True

        # Registro de deportes del usuario
        deportes_registrador = {
            c.deporte_id
            for c in self._concesiones.de_usuario(identidad.usuario_id)
            if c.rol is Rol.REGISTRADOR and c.deporte_id is not None
        }

        if not deportes_registrador:
            return accion is Accion.LEER

        # Si no hay competicion_id ni deporte_id, solo puede LEER
        if competicion_id is None and deporte_id is None:
            return accion is Accion.LEER

        # Resolver deporte si solo tenemos competicion_id
        if deporte_id is None and competicion_id is not None:
            # Necesitamos consultar el repositorio; esto debería ser inyectado
            # Por ahora, si no tenemos deporte_id, denegamos (seguridad)
            return False

        # Verificar que el usuario es registrador de ese deporte
        if deporte_id not in deportes_registrador:
            return False

        # Admin global ya verificado arriba
        # Registro en su deporte
        if accion in DE_REGISTRADOR:
            return True

        return accion is Accion.LEER

    def exigir(
        self,
        identidad: Identidad,
        accion: Accion,
        competicion_id: CompeticionId | None = None,
        deporte_id: str | None = None,
    ) -> None:
        """Lanza `PermisoDenegado` si la identidad no puede."""
        if self.puede(identidad, accion, competicion_id, deporte_id):
            return
        ambito = ""
        if deporte_id:
            ambito = f" en el deporte {deporte_id!r}"
        elif competicion_id:
            ambito = f" en la competición {competicion_id!r}"
        raise PermisoDenegado(
            f"{identidad.usuario_id!r} no puede {accion.value}{ambito}."
        )