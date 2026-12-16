"""Permisos del registrador por deporte en la interfaz."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import sistema as muestra
from itc_deporte.aplicacion.permisos import Concesion, Rol

APP_PATH = str(Path(__file__).resolve().parents[2] / "app.py")


def _abrir(como=None):
    app = AppTest.from_file(APP_PATH, default_timeout=60).run()
    if como is not None:
        app.sidebar.text_input[0].set_value(como.email)
        app.sidebar.text_input[1].set_value("da-igual")
        app = next(b for b in app.sidebar.button if "Entrar" in b.label).click().run()
    return next(
        b for b in app.main.button if "Entrar a los Intercursos" in b.label
    ).click().run()


def _tiene_controles_de_jugadores(app) -> bool:
    return any((campo.key or "").startswith("jug-nombre-") for campo in app.text_input)


@pytest.fixture
def liga(montar):
    return montar(muestra.con_liga_en_marcha())


class TestJugadoresPorDeporte:
    def test_el_registrador_de_su_deporte_agrega_y_retira(self, liga):
        app = _abrir(muestra.PROFE)
        assert _tiene_controles_de_jugadores(app)

        app.text_input(key="jug-nombre-microfutbol-e1").set_value("Ana Torres")
        app.number_input(key="jug-dorsal-microfutbol-e1").set_value(7)
        agregar = next(
            b
            for b in app.button
            if b.key == "FormSubmitter:agregar-jugador-microfutbol-e1-Agregar"
        )
        app = agregar.click().run()

        participante = next(
            p for p in liga.participantes.de_competicion(muestra.MICRO)
            if p.id == "microfutbol-e1"
        )
        assert [m.nombre for m in participante.miembros] == ["Ana Torres"]

        retirar = next(
            b for b in app.button if b.key == f"retirar-jugador-{participante.miembros[0].id}"
        )
        app = retirar.click().run()
        participante = next(
            p for p in liga.participantes.de_competicion(muestra.MICRO)
            if p.id == "microfutbol-e1"
        )
        assert participante.miembros == ()
        assert not app.exception

    def test_el_registrador_de_otro_deporte_no_ve_los_controles(self, liga):
        otro = liga.servicios.autenticador.invitar("voley@itc.edu.co")
        liga.concesiones.otorgar(
            Concesion(otro.usuario_id, Rol.REGISTRADOR, "voleyball")
        )
        app = _abrir(otro)
        assert not _tiene_controles_de_jugadores(app)

    def test_el_visitante_no_ve_los_controles(self, liga):
        assert not _tiene_controles_de_jugadores(_abrir(muestra.MIRON))


class TestCuadroPorDeporte:
    def test_el_registrador_genera_el_cuadro_de_su_deporte(self, liga):
        app = _abrir(muestra.PROFE)
        generar = next(b for b in app.button if "Generar cuadro" in b.label)
        app = generar.click().run()
        assert not app.exception
        assert liga.enfrentamientos.de_fase(f"{muestra.MICRO}:1")

    def test_el_registrador_no_regenera_ni_administra_el_cuadro(self, liga):
        app = _abrir(muestra.PROFE)
        next(b for b in app.button if "Generar cuadro" in b.label).click().run()

        app = _abrir(muestra.PROFE)
        assert not any("Generar cuadro" in b.label for b in app.button)
        assert not any("Eliminar cuadro" in b.label for b in app.button)
        assert not any("Intercambiar" in b.label for b in app.button)
        assert not any("Borrar resultado" in b.label for b in app.button)
