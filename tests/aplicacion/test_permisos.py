"""Roles, concesiones y permisos.

El entregable de la fase es `TestElPermisoNoEsCosmetico`: los casos de uso se
invocan aquí directamente, sin pasar por ninguna interfaz, y aun así fallan
cuando el actor no tiene permiso. En el sistema anterior el rol solo escondía
botones, así que este mismo código habría funcionado sin obstáculo.

Cambio de modelo (Adenda 4): el Registrador es una concesión por DEPORTE
(microfutbol, baloncesto, voleyball, balonmano), no por competición.
Su alcance son TODAS las competiciones de ese deporte (Intercursos + Intercolegiados).
"""
from __future__ import annotations

import pytest

from itc_deporte.aplicacion.errores import ErrorDeAplicacion
from itc_deporte.aplicacion.permisos import (
    ANONIMO,
    Accion,
    Concesion,
    Identidad,
    PermisoDenegado,
    Politica,
    Rol,
)
from itc_deporte.infraestructura.autenticacion import (
    AutenticadorEnMemoria,
    ConcesionesEnMemoria,
)

ADMIN = Identidad("admin", "admin@itc.edu.co")
PROFE = Identidad("profe", "profe@itc.edu.co")
OTRO = Identidad("otro", "otro@itc.edu.co")


@pytest.fixture
def politica():
    """Registrador de microfutbol, Admin global."""
    return Politica(
        ConcesionesEnMemoria(
            [
                Concesion("admin", Rol.ADMIN),
                Concesion("profe", Rol.REGISTRADOR, "microfutbol"),
            ]
        )
    )


class TestConcesion:
    def test_un_registrador_necesita_deporte(self):
        """La decisión del plan, impuesta por el tipo: no es un rol global."""
        with pytest.raises(ErrorDeAplicacion, match="por deporte"):
            Concesion("profe", Rol.REGISTRADOR)

    def test_un_admin_no_se_otorga_por_deporte(self):
        with pytest.raises(ErrorDeAplicacion, match="global"):
            Concesion("admin", Rol.ADMIN, "microfutbol")

    def test_visitante_no_se_otorga(self):
        """Es lo que se es sin concesión alguna."""
        with pytest.raises(ErrorDeAplicacion, match="sin concesión"):
            Concesion("alguien", Rol.VISITANTE, "microfutbol")

    def test_el_admin_es_global(self):
        assert Concesion("admin", Rol.ADMIN).es_global

    def test_el_registrador_no_es_global(self):
        assert not Concesion("profe", Rol.REGISTRADOR, "microfutbol").es_global

    def test_rechaza_usuario_vacio(self):
        with pytest.raises(ErrorDeAplicacion):
            Concesion("", Rol.ADMIN)


class TestIdentidad:
    def test_rechaza_usuario_vacio(self):
        with pytest.raises(ErrorDeAplicacion):
            Identidad("")

    def test_el_correo_es_opcional(self):
        assert Identidad("u1").email is None


class TestRolesEfectivos:
    def test_cualquiera_es_visitante(self, politica):
        assert politica.roles_de(ANONIMO) == frozenset({Rol.VISITANTE})

    def test_el_admin_es_global(self, politica):
        assert Rol.ADMIN in politica.roles_de(ADMIN, deporte_id="microfutbol")

    def test_el_registrador_es_de_su_deporte(self, politica):
        """El registrador de microfutbol tiene rol en competiciones de microfutbol."""
        assert Rol.REGISTRADOR in politica.roles_de(PROFE, deporte_id="microfutbol")

    def test_fuera_de_su_deporte_es_visitante(self, politica):
        """El registrador de microfutbol es visitante en baloncesto."""
        assert politica.roles_de(PROFE, deporte_id="baloncesto") == frozenset({Rol.VISITANTE})

    def test_sin_deporte_es_visitante(self, politica):
        assert politica.roles_de(PROFE) == frozenset({Rol.VISITANTE})

    def test_al_anonimo_no_se_le_consulta_el_repositorio(self, politica):
        """La regresión del fallo que tumbó producción.

        `ANONIMO` no lleva un id de usuario de verdad. Preguntar por él a la
        base reventaba: `concesiones.usuario_id` es `uuid` y Postgres rechaza
        `'anonimo'`. Solo se llegaba a este camino con la base vacía, que es
        justo el estado de un despliegue recién montado.
        """

        class RepositorioQueProtesta:
            def de_usuario(self, usuario_id):
                raise AssertionError(
                    f"no se debe preguntar por {usuario_id!r}: no es un usuario"
                )

        assert Politica(RepositorioQueProtesta()).roles_de(ANONIMO) == frozenset(
            {Rol.VISITANTE}
        )


class TestQuienPuedeQue:
    @pytest.mark.parametrize("accion", list(Accion))
    def test_el_admin_puede_todo(self, politica, accion):
        assert politica.puede(ADMIN, accion, deporte_id="microfutbol")

    @pytest.mark.parametrize(
        "accion",
        [
            Accion.LEER,
            Accion.INSCRIBIR_PARTICIPANTE,
            Accion.REGISTRAR_RESULTADO,
            Accion.GESTIONAR_JUGADORES,
            Accion.GENERAR_CUADRO,
        ],
    )
    def test_el_registrador_puede_lo_suyo_en_su_deporte(self, politica, accion):
        assert politica.puede(PROFE, accion, deporte_id="microfutbol")

    @pytest.mark.parametrize(
        "accion",
        [
            Accion.SORTEAR,
            Accion.CREAR_COMPETICION,
            Accion.ADMINISTRAR_COMPETICION,
            Accion.GESTIONAR_REGISTRADORES,
        ],
    )
    def test_el_registrador_no_administra(self, politica, accion):
        assert not politica.puede(PROFE, accion, deporte_id="microfutbol")

    def test_el_registrador_no_puede_en_otro_deporte(self, politica):
        assert not politica.puede(PROFE, Accion.REGISTRAR_RESULTADO, deporte_id="baloncesto")

    def test_cualquiera_puede_leer(self, politica):
        assert politica.puede(ANONIMO, Accion.LEER, deporte_id="microfutbol")
        assert politica.puede(OTRO, Accion.LEER)

    def test_un_desconocido_no_puede_escribir(self, politica):
        assert not politica.puede(OTRO, Accion.REGISTRAR_RESULTADO, deporte_id="microfutbol")

    def test_exigir_deja_pasar_a_quien_puede(self, politica):
        politica.exigir(ADMIN, Accion.SORTEAR, deporte_id="microfutbol")

    def test_exigir_corta_a_quien_no(self, politica):
        with pytest.raises(PermisoDenegado, match="sortear"):
            politica.exigir(PROFE, Accion.SORTEAR, deporte_id="microfutbol")

    def test_el_mensaje_nombra_el_deporte(self, politica):
        with pytest.raises(PermisoDenegado, match="baloncesto"):
            politica.exigir(PROFE, Accion.REGISTRAR_RESULTADO, deporte_id="baloncesto")


class TestCrearCompeticionSoloAdmin:
    """Crear competiciones es SOLO del Admin (Adenda 4)."""

    def test_el_registrador_NO_puede_crear(self, politica):
        assert not politica.puede(PROFE, Accion.CREAR_COMPETICION)

    def test_el_admin_puede_crear(self, politica):
        assert politica.puede(ADMIN, Accion.CREAR_COMPETICION)

    def test_quien_no_tiene_concesion_no_puede(self, politica):
        assert not politica.puede(OTRO, Accion.CREAR_COMPETICION)

    def test_anonimo_no_puede(self, politica):
        assert not politica.puede(ANONIMO, Accion.CREAR_COMPETICION)

    def test_crear_no_arrastra_otras_acciones(self, politica):
        assert not politica.puede(PROFE, Accion.SORTEAR, deporte_id="microfutbol")
        assert not politica.puede(PROFE, Accion.ADMINISTRAR_COMPETICION, deporte_id="microfutbol")


class TestConcesionesEnMemoria:
    def test_otorgar_y_consultar(self):
        repo = ConcesionesEnMemoria()
        repo.otorgar(Concesion("profe", Rol.REGISTRADOR, "microfutbol"))
        assert len(repo.de_usuario("profe")) == 1
        assert len(repo.de_deporte("microfutbol")) == 1

    def test_otorgar_dos_veces_no_duplica(self):
        repo = ConcesionesEnMemoria()
        for _ in range(2):
            repo.otorgar(Concesion("profe", Rol.REGISTRADOR, "microfutbol"))
        assert len(repo.de_usuario("profe")) == 1

    def test_segundo_deporte_falla(self):
        """Un registrador no puede tener dos deportes."""
        repo = ConcesionesEnMemoria()
        repo.otorgar(Concesion("profe", Rol.REGISTRADOR, "microfutbol"))
        with pytest.raises(ValueError, match="ya es registrador de microfutbol"):
            repo.otorgar(Concesion("profe", Rol.REGISTRADOR, "baloncesto"))

    def test_revocar(self):
        repo = ConcesionesEnMemoria([Concesion("profe", Rol.REGISTRADOR, "microfutbol")])
        repo.revocar("profe", "microfutbol")
        assert repo.de_usuario("profe") == ()

    def test_revocar_un_deporte_no_toca_el_admin(self):
        repo = ConcesionesEnMemoria(
            [
                Concesion("profe", Rol.REGISTRADOR, "microfutbol"),
                Concesion("profe", Rol.ADMIN),
            ]
        )
        repo.revocar("profe", "microfutbol")
        assert [c.deporte_id for c in repo.de_usuario("profe") if c.rol.name == "REGISTRADOR"] == []
        assert any(c.rol is Rol.ADMIN for c in repo.de_usuario("profe"))

    def test_revocar_lo_que_no_existe_no_revienta(self):
        ConcesionesEnMemoria().revocar("nadie", "microfutbol")


class TestAutenticadorEnMemoria:
    def test_identificar(self):
        auth = AutenticadorEnMemoria([ADMIN])
        sesion = auth.iniciar_sesion(ADMIN.email, "")
        assert auth.identificar(sesion.token) == ADMIN

    def test_un_token_desconocido_no_identifica(self):
        assert AutenticadorEnMemoria().identificar("fantasma") is None

    def test_el_id_de_usuario_no_sirve_como_token(self):
        """La regresión del fallo que llegó a producción.

        Este doble aceptaba el UUID como token; el adaptador de Supabase no.
        Mientras el doble fue más permisivo, la interfaz guardaba el id, todos
        los tests pasaban y en producción nadie llegaba a ser administrador.
        """
        auth = AutenticadorEnMemoria([ADMIN])
        assert auth.identificar(ADMIN.usuario_id) is None

    def test_sin_credenciales_no_hay_sesion(self):
        assert AutenticadorEnMemoria().iniciar_sesion("nadie@itc.edu.co", "") is None

    def test_buscar_por_correo(self):
        auth = AutenticadorEnMemoria([PROFE])
        assert auth.por_email("profe@itc.edu.co") == PROFE

    def test_invitar_da_de_alta(self):
        auth = AutenticadorEnMemoria()
        invitado = auth.invitar("nuevo@itc.edu.co")
        assert auth.por_email("nuevo@itc.edu.co") == invitado

    def test_invitar_a_quien_ya_esta_lo_devuelve(self):
        auth = AutenticadorEnMemoria([PROFE])
        assert auth.invitar("profe@itc.edu.co") == PROFE