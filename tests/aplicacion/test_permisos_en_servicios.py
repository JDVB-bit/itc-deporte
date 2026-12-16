"""El entregable de la Fase 6.

Los casos de uso se invocan aquí **directamente**, sin interfaz de por medio, y
aun así fallan cuando el actor no tiene permiso. En el sistema anterior el rol
solo escondía botones (`app.py:350`, `app.py:414`): este mismo código habría
funcionado sin obstáculo.

Cambio de modelo (Adenda 4): el Registrador es una concesión por DEPORTE
(microfutbol, baloncesto, voleyball, balonmano), no por competición.
Su alcance son TODAS las competiciones de ese deporte (Intercursos + Intercolegiados).
"""
from __future__ import annotations

import datetime as dt
import random

import pytest

from itc_deporte.aplicacion.errores import NoEncontrado
from itc_deporte.aplicacion.permisos import (
    ANONIMO,
    Accion,
    Concesion,
    Identidad,
    PermisoDenegado,
    Politica,
    Rol,
)
from itc_deporte.aplicacion.servicios import (
    ServicioDeClasificacion,
    ServicioDeCompeticiones,
    ServicioDeCuadroFinal,
    ServicioDeInscripciones,
    ServicioDeRegistradores,
    ServicioDeResultados,
    ServicioDeSorteo,
)
from itc_deporte.infraestructura.autenticacion import (
    AutenticadorEnMemoria,
    ConcesionesEnMemoria,
)
from itc_deporte.domain.calendario import Calendario
from itc_deporte.domain.competicion import (
    Competicion,
    Deporte,
    EstadoCompeticion,
    FaseDeGrupos,
    FaseEliminatoria,
    ReglasDeCompeticion,
)
from itc_deporte.domain.enfrentamiento import Enfrentamiento, Marcador
from itc_deporte.domain.reglas.fixture import ConfigFixture
from itc_deporte.domain.reglas.puntuacion import PorSets
from itc_deporte.infraestructura.memoria import (
    CompeticionesEnMemoria,
    EnfrentamientosEnMemoria,
    ParticipantesEnMemoria,
)

MICROFUTBOL = Deporte("microfutbol", "Microfútbol", "⚽")
BALONCESTO = Deporte("baloncesto", "Baloncesto", "🏀")
VOLEIBOL = Deporte("voleyball", "Voleyball", "🏐")
BALONMANO = Deporte("balonmano", "Balonmano", "🤾")

LUNES = dt.date(2026, 7, 20)

ADMIN = Identidad("admin", "admin@itc.edu.co")
REGISTRADOR_MICRO = Identidad("registrador-micro", "registrador-micro@itc.edu.co")
REGISTRADOR_BALONCESTO = Identidad("registrador-baloncesto", "registrador-baloncesto@itc.edu.co")
CURIOSO = Identidad("curioso", "alguien@itc.edu.co")


@pytest.fixture
def repos():
    return {
        "competiciones": CompeticionesEnMemoria(),
        "participantes": ParticipantesEnMemoria(),
        "enfrentamientos": EnfrentamientosEnMemoria(),
        "concesiones": ConcesionesEnMemoria(
            [
                Concesion("admin", Rol.ADMIN),
                Concesion("registrador-micro", Rol.REGISTRADOR, "microfutbol"),
                Concesion("registrador-baloncesto", Rol.REGISTRADOR, "baloncesto"),
            ]
        ),
        "autenticador": AutenticadorEnMemoria([
            ADMIN,
            REGISTRADOR_MICRO,
            REGISTRADOR_BALONCESTO,
            CURIOSO,
        ]),
    }


@pytest.fixture
def servicios(repos):
    politica = Politica(repos["concesiones"])
    clasificacion = ServicioDeClasificacion(
        repos["competiciones"], repos["participantes"], repos["enfrentamientos"]
    )
    return {
        "competiciones": ServicioDeCompeticiones(
            repos["competiciones"], repos["concesiones"], politica
        ),
        "inscripciones": ServicioDeInscripciones(
            repos["competiciones"], repos["participantes"], politica
        ),
        "sorteo": ServicioDeSorteo(
            repos["competiciones"],
            repos["participantes"],
            repos["enfrentamientos"],
            politica,
            azar=random.Random(42),
        ),
        "resultados": ServicioDeResultados(
            repos["enfrentamientos"], repos["competiciones"], politica
        ),
        "clasificacion": clasificacion,
        "cuadro": ServicioDeCuadroFinal(
            repos["competiciones"], repos["enfrentamientos"], clasificacion, politica
        ),
        "registradores": ServicioDeRegistradores(
            repos["competiciones"],
            repos["concesiones"],
            repos["autenticador"],
            politica,
        ),
    }


def competicion_de_prueba(id_="c1", nombre="Prueba", deporte=MICROFUTBOL, puntuacion=None):
    """Arma una competición a mano, que es como se crean ahora.

    Reproduce la configuración con la que opera el ITC —siete jornadas, sábados
    a las 15:00, cuadro a 16— sin que eso sea una plantilla precargada.
    """
    reglas = ReglasDeCompeticion(puntuacion=puntuacion) if puntuacion else ReglasDeCompeticion()
    return Competicion(
        id=id_,
        nombre=nombre,
        deporte=deporte,
        fases=(
            FaseDeGrupos(
                f"{id_}:0", "Fase de grupos", 0,
                config_fixture=ConfigFixture(jornadas_forzadas=7),
            ),
            FaseEliminatoria(
                f"{id_}:1", "Eliminación directa", 1,
                fixture="eliminacion_directa", cupos=16,
            ),
        ),
        reglas=reglas,
        calendario=Calendario(dia_de_la_semana=5, hora=dt.time(15, 0)),
    )


def crear_liga(servicios, deporte=None, inscritos=4):
    servicios["competiciones"].crear(
        ADMIN, competicion_de_prueba(deporte=deporte or MICROFUTBOL)
    )
    for i in range(1, inscritos + 1):
        servicios["inscripciones"].inscribir(ADMIN, "c1", f"p{i}", f"Equipo {i}")
    return "c1:0", "c1:1"


class TestCrearCompeticiones:
    """Solo el Admin puede crear competiciones (Adenda 4)."""

    def test_un_visitante_no_puede(self, servicios):
        with pytest.raises(PermisoDenegado, match="crear_competicion"):
            servicios["competiciones"].crear(CURIOSO, competicion_de_prueba("c9", "Nueva"))

    def test_un_anonimo_tampoco(self, servicios):
        with pytest.raises(PermisoDenegado):
            servicios["competiciones"].crear(ANONIMO, competicion_de_prueba("c9", "Nueva"))

    def test_un_registrador_NO_puede_crear(self, servicios):
        """Registradores NO pueden crear competiciones (solo Admin)."""
        with pytest.raises(PermisoDenegado, match="crear_competicion"):
            servicios["competiciones"].crear(
                REGISTRADOR_MICRO, competicion_de_prueba("c9", "Nueva")
            )

    def test_el_admin_puede_crear(self, servicios):
        creada = servicios["competiciones"].crear(ADMIN, competicion_de_prueba("c9", "Nueva"))
        assert creada.id == "c9"

    def test_un_visitante_no_cambia_el_estado(self, servicios):
        crear_liga(servicios, inscritos=1)
        with pytest.raises(PermisoDenegado):
            servicios["competiciones"].cambiar_estado(
                CURIOSO, "c1", EstadoCompeticion.FINALIZADA
            )


class TestAlcanceDeLaConcesion:
    """El registrador de microfutbol tiene acceso a TODAS las competiciones de microfutbol."""

    def test_un_registrador_inscribe_en_su_deporte(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        inscrito = servicios["inscripciones"].inscribir(
            REGISTRADOR_MICRO, "c1", "p9", "Los Nuevos"
        )
        assert inscrito.nombre == "Los Nuevos"

    def test_un_registrador_NO_inscribe_en_otro_deporte(self, servicios):
        """El registrador de microfutbol NO puede inscribir en baloncesto."""
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        # Crear una competición de baloncesto
        servicios["competiciones"].crear(ADMIN, competicion_de_prueba("c2", "Otra", deporte=BALONCESTO))
        with pytest.raises(PermisoDenegado, match="baloncesto"):
            servicios["inscripciones"].inscribir(REGISTRADOR_MICRO, "c2", "p9", "Ajenos")

    def test_un_registrador_no_sortea(self, servicios):
        """Ejecutar sorteos es del Admin."""
        grupos, _ = crear_liga(servicios)
        with pytest.raises(PermisoDenegado, match="sortear"):
            servicios["sorteo"].sortear(REGISTRADOR_MICRO, "c1", grupos, desde=LUNES)

    def test_un_registrador_registra_resultados_en_su_deporte(self, servicios):
        grupos, _ = crear_liga(servicios)
        partido = servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)[0]
        cerrado = servicios["resultados"].registrar(
            REGISTRADOR_MICRO, partido.id, Marcador(2, 1)
        )
        assert cerrado.esta_finalizado

    def test_el_ambito_sale_del_partido_no_de_quien_llama(self, servicios, repos):
        """Un registrador de microfutbol no toca un partido de baloncesto aunque lo pida por id."""
        servicios["competiciones"].crear(ADMIN, competicion_de_prueba("c2", "Otra", deporte=BALONCESTO))
        repos["enfrentamientos"].guardar(
            Enfrentamiento("x1", "a", "b", competicion_id="c2", fase_id="c2:0")
        )
        with pytest.raises(PermisoDenegado, match="baloncesto"):
            servicios["resultados"].registrar(REGISTRADOR_MICRO, "x1", Marcador(1, 0))

    def test_un_visitante_no_registra_resultados(self, servicios):
        grupos, _ = crear_liga(servicios)
        partido = servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)[0]
        with pytest.raises(PermisoDenegado):
            servicios["resultados"].registrar(CURIOSO, partido.id, Marcador(2, 1))

    def test_un_visitante_no_retira_participantes(self, servicios):
        crear_liga(servicios, inscritos=2)
        with pytest.raises(PermisoDenegado):
            servicios["inscripciones"].retirar(CURIOSO, "p1")


class TestCuadroFinalConPermisos:
    """Registradores SÍ pueden generar el cuadro (Adenda 4B), pero no regenerar si ya existe."""

    def test_registrador_genera_cuadro_en_su_deporte(self, servicios):
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        actualizado = servicios["cuadro"].generar(
            REGISTRADOR_MICRO, "c1", copa, desde_fase=grupos
        )
        assert actualizado.total_rondas >= 1

    def test_registrador_NO_regenera_cuadro_existente(self, servicios):
        """Si el cuadro ya existe, solo el admin puede regenerar."""
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        servicios["cuadro"].generar(ADMIN, "c1", copa, desde_fase=grupos)
        with pytest.raises(PermisoDenegado, match="ya existe"):
            servicios["cuadro"].generar(REGISTRADOR_MICRO, "c1", copa, desde_fase=grupos)

    def test_registrador_NO_genera_en_otro_deporte(self, servicios):
        # crear_liga crea una competición de BALONCESTO con id auto-generado
        grupos, copa = crear_liga(servicios, deporte=BALONCESTO)
        # Obtener el id de la competición creada (es la última en la lista)
        comps = list(servicios["competiciones"].listar())
        comp_baloncesto = [c for c in comps if c.deporte.id == "baloncesto"][-1]
        comp_id = comp_baloncesto.id
        fase_grupos = [f for f in comp_baloncesto.fases if isinstance(f, FaseDeGrupos)][0].id
        # El registrador de microfutbol NO puede generar cuadro en baloncesto
        with pytest.raises(PermisoDenegado, match="baloncesto"):
            servicios["cuadro"].generar(REGISTRADOR_MICRO, comp_id, copa, desde_fase=fase_grupos)

    def test_registrador_carga_resultados_en_cuadro(self, servicios):
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        servicios["cuadro"].generar(ADMIN, "c1", copa, desde_fase=grupos)
        actualizado = servicios["cuadro"].registrar(
            REGISTRADOR_MICRO, "c1", copa, 0, 0, Marcador(1, 0)
        )
        assert actualizado.slot(0, 0).ganador() is not None

    def test_registrador_NO_elimina_cuadro(self, servicios):
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        servicios["cuadro"].generar(ADMIN, "c1", copa, desde_fase=grupos)
        with pytest.raises(PermisoDenegado, match="administrar_competicion|GENERAR_CUADRO"):
            servicios["cuadro"].eliminar(REGISTRADOR_MICRO, "c1", copa)

    def test_registrador_NO_intercambia_en_cuadro(self, servicios):
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        servicios["cuadro"].generar(ADMIN, "c1", copa, desde_fase=grupos)
        with pytest.raises(PermisoDenegado, match="administrar_competicion"):
            servicios["cuadro"].intercambiar(REGISTRADOR_MICRO, "c1", copa, "p1", "p2")

    def test_registrador_NO_borra_resultado_cuadro(self, servicios):
        grupos, copa = crear_liga(servicios)
        servicios["sorteo"].sortear(ADMIN, "c1", grupos, desde=LUNES)
        servicios["cuadro"].generar(ADMIN, "c1", copa, desde_fase=grupos)
        # El admin registra un resultado
        servicios["cuadro"].registrar(ADMIN, "c1", copa, 0, 0, Marcador(1, 0))
        with pytest.raises(PermisoDenegado, match="administrar_competicion"):
            servicios["cuadro"].borrar_resultado(REGISTRADOR_MICRO, "c1", copa, 0, 0)


class TestLeerEsPublico:
    def test_la_tabla_no_pide_identidad(self, servicios):
        grupos, _ = crear_liga(servicios)
        assert len(servicios["clasificacion"].de_fase("c1", grupos)) == 4

    def test_el_catalogo_de_competiciones_tampoco(self, servicios):
        crear_liga(servicios, inscritos=1)
        assert len(servicios["competiciones"].listar()) == 1


class TestPanelDeRegistradores:
    """Panel de registradores global por deporte (solo admin)."""

    def test_el_admin_otorga_por_correo_en_deporte(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        concesion = servicios["registradores"].otorgar_por_email(
            ADMIN, "microfutbol", "nuevo@itc.edu.co"
        )
        assert concesion.rol is Rol.REGISTRADOR
        assert concesion.deporte_id == "microfutbol"

    def test_invita_a_quien_no_existe(self, servicios, repos):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        servicios["registradores"].otorgar_por_email(ADMIN, "microfutbol", "nuevo@itc.edu.co")
        assert repos["autenticador"].por_email("nuevo@itc.edu.co") is not None

    def test_a_quien_ya_existe_no_lo_duplica(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        concesion = servicios["registradores"].otorgar_por_email(
            ADMIN, "microfutbol", "alguien@itc.edu.co"
        )
        assert concesion.usuario_id == CURIOSO.usuario_id

    def test_otorga_por_usuario_si_no_hay_correo(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        concesion = servicios["registradores"].otorgar_por_usuario(
            ADMIN, "microfutbol", "u9"
        )
        assert concesion.usuario_id == "u9"

    def test_la_concesion_surte_efecto_de_inmediato(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        with pytest.raises(PermisoDenegado):
            servicios["inscripciones"].inscribir(CURIOSO, "c1", "p8", "Antes")
        servicios["registradores"].otorgar_por_email(ADMIN, "microfutbol", "alguien@itc.edu.co")
        assert servicios["inscripciones"].inscribir(CURIOSO, "c1", "p8", "Después")

    def test_revocar_quita_el_permiso(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        servicios["registradores"].otorgar_por_email(ADMIN, "microfutbol", "registrador-nuevo@itc.edu.co")
        servicios["registradores"].revocar(ADMIN, "microfutbol", "registrador-nuevo@itc.edu.co")
        with pytest.raises(PermisoDenegado):
            servicios["inscripciones"].inscribir(
                Identidad("registrador-nuevo@itc.edu.co"), "c1", "p8", "Después"
            )

    def test_lista_los_registradores_por_deporte(self, servicios):
        """El panel lista registradores organizados por deporte."""
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        todos = servicios["registradores"].listar_todos()
        assert "microfutbol" in todos
        assert len(todos["microfutbol"]) >= 1

    def test_los_lista_por_su_correo(self, servicios):
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        todos = servicios["registradores"].listar_todos()
        for regs in todos.values():
            for reg in regs:
                assert reg.etiqueta  # tiene email o usuario_id

    def test_sin_correo_conocido_queda_el_id(self, servicios):
        """Una concesión sobrevive a su usuario el tiempo que tarde el borrado
        en cascada, y el panel tiene que poder pintar esa fila igual."""
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        from itc_deporte.aplicacion.permisos import Concesion, Rol
        # Simular una concesión sin correo (usuario borrado)
        repos_concesiones = ConcesionesEnMemoria()
        repos_concesiones.otorgar(Concesion("fantasma", Rol.REGISTRADOR, "microfutbol"))
        # Usar el servicio con el repo simulado
        from itc_deporte.aplicacion.servicios import ServicioDeRegistradores
        from itc_deporte.infraestructura.autenticacion import AutenticadorEnMemoria
        from itc_deporte.aplicacion.permisos import Politica
        auth = AutenticadorEnMemoria()
        politica = Politica(repos_concesiones)
        serv = ServicioDeRegistradores(
            CompeticionesEnMemoria(), repos_concesiones, auth, politica
        )
        etiquetas = [c.etiqueta for c in serv._de_deporte("microfutbol")]
        assert "fantasma" in etiquetas

    def test_rechaza_segundo_deporte_para_mismo_registrador(self, servicios):
        """Un registrador no puede serlo de dos deportes a la vez."""
        crear_liga(servicios, deporte=MICROFUTBOL, inscritos=1)
        servicios["registradores"].otorgar_por_email(ADMIN, "microfutbol", "registrador-nuevo@itc.edu.co")
        with pytest.raises(ValueError, match="ya es registrador de microfutbol"):
            servicios["registradores"].otorgar_por_email(ADMIN, "baloncesto", "registrador-nuevo@itc.edu.co")

    def test_admin_no_puede_otorgar_a_si_mismo(self, servicios):
        """El admin ya es global, no necesita concesión por deporte."""
        with pytest.raises(ValueError, match="global"):
            servicios["registradores"].otorgar_por_email(ADMIN, "microfutbol", "admin@itc.edu.co")