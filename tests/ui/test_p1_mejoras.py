"""P1: contadores y filtros del calendario, resumen de la tabla y sesión.

Estas pruebas existen para que las mejoras de experiencia no se queden en
«funciona cuando lo miré»: el calendario cuenta lo que hay, filtra sin fingir
que el torneo perdió partidos, la tabla no se inventa un líder antes de jugar,
y cerrar sesión no deja al usuario recordado en la sesión.
"""

from __future__ import annotations

from pathlib import Path

import pytest

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest

import sistema as muestra
from itc_deporte.domain.competicion import FaseDeGrupos
from itc_deporte.infraestructura.supabase.auth import LimiteDeInvitaciones

APP_PATH = str(Path(__file__).resolve().parents[2] / "app.py")


def _entrar(como=None):
    """Abre el torneo de Intercursos, entrando antes si se pide."""
    app = AppTest.from_file(APP_PATH, default_timeout=60).run()
    if como is not None:
        app.sidebar.text_input[0].set_value(como.email)
        app.sidebar.text_input[1].set_value("da-igual")
        app = next(b for b in app.sidebar.button if "Entrar" in b.label).click().run()
    return next(
        b for b in app.main.button if "Entrar a los Intercursos" in b.label
    ).click().run()


def _selectbox(app, etiqueta):
    return next(s for s in app.selectbox if s.label == etiqueta)


def _elegir(app, etiqueta, valor):
    return _selectbox(app, etiqueta).set_value(valor).run()


def _captions(app) -> str:
    return " ".join(c.value for c in app.caption)


def _fase_de_grupos(sistema):
    competicion = next(
        c for c in sistema.servicios.competiciones.listar() if c.id == muestra.MICRO
    )
    return next(
        f for f in competicion.fases_ordenadas if isinstance(f, FaseDeGrupos)
    )


def _partidos(sistema):
    return sistema.servicios.resultados.de_fase(_fase_de_grupos(sistema).id)


def _nombres(sistema) -> dict[str, str]:
    return {p.id: p.nombre for p in sistema.servicios.inscripciones.inscritos(muestra.MICRO)}


@pytest.fixture
def liga(montar):
    return montar(muestra.con_liga_en_marcha())


class TestContadoresDelCalendario:
    def test_cuenta_partidos_jugados_y_pendientes(self, liga):
        app = _entrar(muestra.ADMIN)
        partidos = _partidos(liga)
        jugados = sum(1 for p in partidos if p.marcador is not None)
        metricas = {m.label: m.value for m in app.metric}
        assert metricas["Partidos"] == str(len(partidos))
        assert metricas["Jugados"] == str(jugados)
        assert metricas["Pendientes"] == str(len(partidos) - jugados)


class TestFiltrosDelCalendario:
    def test_sin_filtro_no_anuncia_un_subconjunto(self, liga):
        assert "Mostrando" not in _captions(_entrar(muestra.ADMIN))

    def test_filtrar_por_estado_dice_cuantos_de_cuantos(self, liga):
        app = _entrar(muestra.ADMIN)
        partidos = _partidos(liga)
        jugados = sum(1 for p in partidos if p.marcador is not None)
        app = _elegir(app, "Estado", "Jugados")
        assert (
            f"Mostrando {jugados} de {len(partidos)} partidos."
            in _captions(app)
        )

    def test_filtrar_por_equipo_solo_cuenta_sus_partidos(self, liga):
        app = _entrar(muestra.ADMIN)
        partidos = _partidos(liga)
        nombres = _nombres(liga)
        equipo = nombres[partidos[0].local]
        suyos = sum(
            1
            for p in partidos
            if equipo in {nombres[p.local], nombres[p.visitante]}
        )
        app = _elegir(app, "Equipo", equipo)
        assert (
            f"Mostrando {suyos} de {len(partidos)} partidos."
            in _captions(app)
        )

    def test_filtrar_una_jornada_deja_solo_sus_partidos(self, liga):
        app = _entrar(muestra.ADMIN)
        partidos = _partidos(liga)
        por_jornada: dict[int, list] = {}
        for partido in partidos:
            por_jornada.setdefault(partido.jornada, []).append(partido)
        primera = min(por_jornada)
        app = _elegir(app, "Jornada", primera)
        assert (
            f"Mostrando {len(por_jornada[primera])} de {len(partidos)} partidos."
            in _captions(app)
        )
        visibles = [
            e.label for e in app.expander if e.label.startswith("Jornada")
        ]
        assert len(visibles) == 1, "el filtro dejó pasar otras jornadas"

    def test_las_claves_del_filtro_llevan_competicion_y_fase(self, liga):
        """Streamlit guarda el estado por clave. Una clave fija arrastraría el
        equipo elegido en un torneo al calendario de otro, donde puede no
        existir y hacer fallar el widget."""
        app = _entrar(muestra.ADMIN)
        claves = " ".join(dict(app.session_state).keys())
        fase = _fase_de_grupos(liga)
        assert f"cal-equipo-{muestra.MICRO}-{fase.id}" in claves


class TestResumenDeLaTabla:
    def test_usa_una_etiqueta_generica_y_no_de_un_deporte(self, liga):
        etiquetas = [m.label for m in _entrar(muestra.ADMIN).metric]
        assert "A favor" in etiquetas
        assert not any("Goles" in etiqueta for etiqueta in etiquetas)

    def test_nombra_al_lider_cuando_ya_hay_partidos(self, liga):
        assert "Líder actual" in _captions(_entrar(muestra.ADMIN))

    def test_no_inventa_un_lider_sin_partidos_jugados(self, montar):
        """Nombrar al primero de una tabla en cero sería inventarse un puesto
        que nadie ha ganado."""
        sistema = muestra.vacio()
        sistema.servicios.competiciones.crear(muestra.ADMIN, muestra._microfutbol())
        for indice, nombre in enumerate(("Alfa", "Beta", "Gamma"), start=1):
            sistema.servicios.inscripciones.inscribir(
                muestra.ADMIN, muestra.MICRO, f"{muestra.MICRO}-e{indice}", nombre
            )
        montar(sistema)
        captions = _captions(_entrar(muestra.ADMIN))
        assert "Líder actual" not in captions
        assert "Todavía no se ha jugado ningún partido" in captions


class TestCerrarSesion:
    def test_borra_la_identidad_recordada(self, liga):
        app = _entrar(muestra.ADMIN)
        assert app.session_state["identidad"] is not None

        app = next(
            b for b in app.sidebar.button if "Cerrar sesión" in b.label
        ).click().run()

        assert app.session_state["token"] is None
        assert "identidad" not in app.session_state
        assert "identificado_con" not in app.session_state
        assert not app.exception

    def test_vuelve_a_ofrecer_el_formulario_de_acceso(self, liga):
        app = _entrar(muestra.ADMIN)
        app = next(
            b for b in app.sidebar.button if "Cerrar sesión" in b.label
        ).click().run()
        assert [t.label for t in app.sidebar.text_input] == ["Correo", "Contraseña"]


class TestLimiteDeInvitaciones:
    """El tope de correos no es un fallo del sistema ni un dato inválido: merece
    un aviso y no una traza que tumbe la página."""

    def test_se_avisa_sin_romper_la_pagina(self, montar):
        sistema = muestra.con_liga_en_marcha()

        def al_limite(*_args, **_kwargs):
            raise LimiteDeInvitaciones(
                "se ha alcanzado el límite de correos por hora"
            )

        sistema.servicios.registradores.otorgar_por_email = al_limite
        montar(sistema)

        app = _entrar(muestra.ADMIN)
        next(
            t for t in app.text_input if t.label == "Correo de la persona"
        ).set_value("nuevo@itc.edu.co")
        app = next(b for b in app.button if b.label == "Conceder").click().run()

        assert not app.exception
        assert any("límite de correos" in w.value for w in app.warning)
        assert not any(
            "límite de correos" in e.value for e in app.error
        ), "una cuota del proveedor no es un error de la aplicación"
