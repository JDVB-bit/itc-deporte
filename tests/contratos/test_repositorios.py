"""El contrato de los puertos, escrito una vez.

Cada clase `Contrato*` describe lo que debe cumplir cualquier implementación del
puerto. Las clases `Test*` del final lo ejecutan contra los repositorios en
memoria; cuando exista el adaptador de Supabase, heredará de las mismas clases y
correrá exactamente estas pruebas. Así el repositorio en memoria no puede
divergir del real sin que la suite lo diga.

pytest no recoge las clases `Contrato*` porque no empiezan por `Test`: solo se
ejecutan a través de quien las hereda.
"""

from __future__ import annotations

import inspect
import pytest

from itc_deporte.aplicacion.permisos import Concesion, Rol
from itc_deporte.aplicacion.puertos import (
    RepositorioDeCompeticiones,
    RepositorioDeConcesiones,
    RepositorioDeEnfrentamientos,
    RepositorioDeParticipantes,
)
from itc_deporte.domain.competicion import Competicion, Deporte, FaseDeGrupos
from itc_deporte.domain.enfrentamiento import Enfrentamiento, Marcador
from itc_deporte.domain.participante import Participante
from itc_deporte.infraestructura.autenticacion import ConcesionesEnMemoria
from itc_deporte.infraestructura.memoria import (
    CompeticionesEnMemoria,
    EnfrentamientosEnMemoria,
    ParticipantesEnMemoria,
)

FUTBOL = Deporte("microfutbol", "Microfútbol", "⚽")


def competicion(id_="c1", nombre="Intercursos") -> Competicion:
    return Competicion(id=id_, nombre=nombre, deporte=FUTBOL)


def participante(id_="p1", competicion_id="c1", nombre="Los Tigres") -> Participante:
    return Participante(id=id_, nombre=nombre, competicion_id=competicion_id)


def enfrentamiento(
    id_="e1", local="p1", visitante="p2", fase_id="f1", competicion_id="c1"
) -> Enfrentamiento:
    return Enfrentamiento(
        id_, local, visitante, competicion_id=competicion_id, fase_id=fase_id
    )


# ── Competiciones ────────────────────────────────────────────────────────────


class ContratoDeCompeticiones:
    @pytest.fixture
    def repositorio(self) -> RepositorioDeCompeticiones:
        raise NotImplementedError

    def test_satisface_el_puerto(self, repositorio):
        assert isinstance(repositorio, RepositorioDeCompeticiones)

    def test_lo_guardado_se_recupera(self, repositorio):
        repositorio.guardar(competicion())
        assert repositorio.obtener("c1").nombre == "Intercursos"

    def test_lo_que_no_existe_es_none(self, repositorio):
        assert repositorio.obtener("fantasma") is None

    def test_empieza_vacio(self, repositorio):
        assert repositorio.listar() == ()

    def test_listar_devuelve_todo(self, repositorio):
        repositorio.guardar(competicion("c1"))
        repositorio.guardar(competicion("c2"))
        assert {c.id for c in repositorio.listar()} == {"c1", "c2"}

    def test_guardar_dos_veces_sobrescribe(self, repositorio):
        repositorio.guardar(competicion(nombre="Vieja"))
        repositorio.guardar(competicion(nombre="Nueva"))
        assert len(repositorio.listar()) == 1
        assert repositorio.obtener("c1").nombre == "Nueva"

    def test_conserva_las_fases(self, repositorio):
        repositorio.guardar(competicion().con_fase(FaseDeGrupos("f1", "Grupos", 0)))
        assert len(repositorio.obtener("c1").fases) == 1

    def test_conserva_las_reglas(self, repositorio):
        repositorio.guardar(competicion())
        recuperada = repositorio.obtener("c1")
        assert recuperada.reglas.puntuacion.puntos(Marcador(2, 1)) == (3, 0)

    def test_eliminar_la_quita(self, repositorio):
        repositorio.guardar(competicion())
        repositorio.eliminar("c1")
        assert repositorio.obtener("c1") is None

    def test_eliminar_lo_que_no_existe_no_revienta(self, repositorio):
        repositorio.eliminar("fantasma")

    def test_deporte_de_devuelve_id(self, repositorio):
        repositorio.guardar(competicion())
        assert repositorio.deporte_de("c1") == "microfutbol"

    def test_deporte_de_inexistente_es_none(self, repositorio):
        assert repositorio.deporte_de("fantasma") is None

    def test_admite_una_casilla_de_cuadro_totalmente_vacia(self, repositorio):
        """Una ronda del cuadro que aún no conoce a ninguno de los dos lados —
        el estado en que `Bracket.desde_clasificados` deja las rondas
        posteriores a la primera. El dominio lo permite; el CHECK de Supabase
        lo rechazaba por la semántica de `IS DISTINCT FROM` con NULL."""
        vacia = Enfrentamiento(
            "e-vacia", None, None, competicion_id="c1", fase_id="f1", ronda=1, slot=0
        )
        repositorio.guardar(vacia)
        assert repositorio.obtener("e-vacia").local is None


# ── Participantes ────────────────────────────────────────────────────────────


class ContratoDeParticipantes:
    @pytest.fixture
    def repositorio(self) -> RepositorioDeParticipantes:
        raise NotImplementedError

    def test_satisface_el_puerto(self, repositorio):
        assert isinstance(repositorio, RepositorioDeParticipantes)

    def test_lo_guardado_se_recupera(self, repositorio):
        repositorio.guardar(participante())
        assert repositorio.obtener("p1").nombre == "Los Tigres"

    def test_lo_que_no_existe_es_none(self, repositorio):
        assert repositorio.obtener("fantasma") is None

    def test_filtra_por_competicion(self, repositorio):
        repositorio.guardar(participante("p1", competicion_id="c1"))
        repositorio.guardar(participante("p2", competicion_id="c1"))
        repositorio.guardar(participante("p3", competicion_id="c2"))
        assert {p.id for p in repositorio.de_competicion("c1")} == {"p1", "p2"}

    def test_una_competicion_sin_inscritos_da_vacio(self, repositorio):
        assert repositorio.de_competicion("c9") == ()

    def test_solo_salen_los_de_esa_competicion(self, repositorio):
        """Antes este test guardaba un participante sin competición y esperaba
        que no saliera en ninguna. Ese estado no existe: la base lo rechazaba
        con una violación de restricción, y el dominio ya no deja construirlo."""
        repositorio.guardar(participante("p1", competicion_id="c1"))
        repositorio.guardar(participante("p2", competicion_id="c2"))
        assert [p.id for p in repositorio.de_competicion("c2")] == ["p2"]

    def test_guardar_dos_veces_sobrescribe(self, repositorio):
        repositorio.guardar(participante(nombre="Los Tigres"))
        repositorio.guardar(participante(nombre="Las Panteras"))
        assert len(repositorio.de_competicion("c1")) == 1
        assert repositorio.obtener("p1").nombre == "Las Panteras"

    def test_conserva_los_miembros(self, repositorio):
        from itc_deporte.domain.participante import Miembro

        repositorio.guardar(participante().con_miembro(Miembro("m1", "Ana", 7)))
        recuperado = repositorio.obtener("p1")
        assert recuperado.miembros == (Miembro("m1", "Ana", 7),)

    def test_conserva_la_division(self, repositorio):
        """Inscribir con su curso, que es lo que pide el formulario.

        El hueco por el que se coló el fallo: ningún test de contrato guardaba
        un participante con división, así que nadie vio que `participantes`
        referencia `divisiones` con una clave ajena y que **nada** escribía
        nunca en esa tabla. En memoria daba igual; contra Postgres, inscribir a
        un equipo con su curso era una violación de restricción. Inscribir sin
        curso no fallaba —una clave ajena compuesta con un lado nulo no se
        comprueba—, y por eso el camino roto era justo el que se usa.
        """
        from dataclasses import replace

        repositorio.guardar(replace(participante(), division_id="601"))
        assert repositorio.obtener("p1").division_id == "601"

    def test_dos_participantes_comparten_division(self, repositorio):
        """La segunda inscripción no puede chocar con la división ya creada."""
        from dataclasses import replace

        repositorio.guardar(replace(participante("p1"), division_id="601"))
        repositorio.guardar(replace(participante("p2"), division_id="601"))
        assert len(repositorio.de_competicion("c1")) == 2

    def test_eliminar_lo_quita(self, repositorio):
        repositorio.guardar(participante())
        repositorio.eliminar("p1")
        assert repositorio.obtener("p1") is None

    def test_eliminar_lo_que_no_existe_no_revienta(self, repositorio):
        repositorio.eliminar("fantasma")


# ── Enfrentamientos ──────────────────────────────────────────────────────────


class ContratoDeEnfrentamientos:
    @pytest.fixture
    def repositorio(self) -> RepositorioDeEnfrentamientos:
        raise NotImplementedError

    def test_satisface_el_puerto(self, repositorio):
        assert isinstance(repositorio, RepositorioDeEnfrentamientos)

    def test_lo_guardado_se_recupera_por_fase(self, repositorio):
        repositorio.guardar(enfrentamiento())
        assert len(repositorio.de_fase("f1")) == 1

    def test_se_recupera_por_id(self, repositorio):
        repositorio.guardar(enfrentamiento())
        assert repositorio.obtener("e1").local == "p1"

    def test_lo_que_no_existe_es_none(self, repositorio):
        assert repositorio.obtener("fantasma") is None

    def test_una_fase_sin_partidos_da_vacio(self, repositorio):
        assert repositorio.de_fase("f9") == ()

    def test_las_fases_no_se_mezclan(self, repositorio):
        repositorio.guardar(enfrentamiento("e1"))
        repositorio.guardar(enfrentamiento("e2", fase_id="f2"))
        assert {e.id for e in repositorio.de_fase("f1")} == {"e1"}

    def test_guardar_muchos_los_guarda_todos(self, repositorio):
        partidos = [enfrentamiento(f"e{i}", "p1", f"p{i + 2}") for i in range(5)]
        repositorio.guardar_muchos(partidos)
        assert len(repositorio.de_fase("f1")) == 5

    def test_guardar_muchos_sobre_lo_ya_guardado_actualiza(self, repositorio):
        repositorio.guardar(enfrentamiento("e1"))
        cerrado = enfrentamiento("e1").finalizar(Marcador(2, 0))
        repositorio.guardar_muchos([cerrado])
        assert len(repositorio.de_fase("f1")) == 1
        assert repositorio.obtener("e1").esta_finalizado

    def test_guardar_muchos_con_lista_vacia_no_hace_nada(self, repositorio):
        repositorio.guardar_muchos([])
        assert repositorio.de_fase("f1") == ()

    def test_conserva_el_marcador(self, repositorio):
        repositorio.guardar(enfrentamiento().finalizar(Marcador(3, 1)))
        assert repositorio.obtener("e1").marcador == Marcador(3, 1)

    def test_eliminar_de_fase_vacia_solo_esa_fase(self, repositorio):
        repositorio.guardar(enfrentamiento("e1"))
        repositorio.guardar(enfrentamiento("e2", fase_id="f2"))
        repositorio.eliminar_de_fase("f1")
        assert repositorio.de_fase("f1") == ()
        assert len(repositorio.de_fase("f2")) == 1

    def test_eliminar_una_fase_inexistente_no_revienta(self, repositorio):
        repositorio.eliminar_de_fase("fantasma")



# ── Concesiones ──────────────────────────────────────────────────────────────


class ContratoDeConcesiones:
    @pytest.fixture
    def repositorio(self) -> RepositorioDeConcesiones:
        raise NotImplementedError

    @pytest.fixture
    def usuario(self) -> str:
        """Un usuario que exista de verdad.

        En memoria vale cualquier cadena; contra Supabase tiene que ser un UUID
        de `auth.users`, porque `concesiones.usuario_id` lo referencia. Lo
        aporta cada implementación.
        """
        return "u1"

    def test_satisface_el_puerto(self, repositorio):
        assert isinstance(repositorio, RepositorioDeConcesiones)

    def test_lo_otorgado_se_consulta_por_usuario(self, repositorio, usuario):
        repositorio.otorgar(Concesion(usuario, Rol.REGISTRADOR, "microfutbol"))
        assert len(repositorio.de_usuario(usuario)) == 1

    def test_y_por_deporte(self, repositorio, usuario):
        repositorio.otorgar(Concesion(usuario, Rol.REGISTRADOR, "microfutbol"))
        assert len(repositorio.de_deporte("microfutbol")) == 1

    def test_un_usuario_sin_concesiones_da_vacio(self, repositorio, usuario):
        assert repositorio.de_usuario(usuario) == ()

    def test_otorgar_dos_veces_no_duplica(self, repositorio, usuario):
        for _ in range(2):
            repositorio.otorgar(Concesion(usuario, Rol.REGISTRADOR, "microfutbol"))
        assert len(repositorio.de_usuario(usuario)) == 1

    def test_conserva_el_rol(self, repositorio, usuario):
        repositorio.otorgar(Concesion(usuario, Rol.REGISTRADOR, "microfutbol"))
        assert repositorio.de_usuario(usuario)[0].rol is Rol.REGISTRADOR

    def test_una_concesion_global_no_lleva_deporte(self, repositorio, usuario):
        repositorio.otorgar(Concesion(usuario, Rol.ADMIN))
        assert repositorio.de_usuario(usuario)[0].deporte_id is None

    def test_revocar_un_deporte_no_toca_los_demas(self, repositorio, usuario):
        # Un registrador no puede tener dos deportes; usamos dos usuarios
        repositorio.otorgar(Concesion(usuario, Rol.REGISTRADOR, "microfutbol"))
        repositorio.otorgar(Concesion("u2", Rol.REGISTRADOR, "baloncesto"))
        repositorio.revocar(usuario, "microfutbol")
        assert repositorio.de_usuario(usuario) == ()
        assert len(repositorio.de_deporte("baloncesto")) == 1

    def test_revocar_la_global(self, repositorio, usuario):
        repositorio.otorgar(Concesion(usuario, Rol.ADMIN))
        repositorio.revocar(usuario)
        assert repositorio.de_usuario(usuario) == ()

    def test_revocar_lo_que_no_existe_no_revienta(self, repositorio, usuario):
        repositorio.revocar(usuario, "microfutbol")


# ── Implementaciones ─────────────────────────────────────────────────────────


class TestCompeticionesEnMemoria(ContratoDeCompeticiones):
    @pytest.fixture
    def repositorio(self):
        return CompeticionesEnMemoria()


class TestParticipantesEnMemoria(ContratoDeParticipantes):
    @pytest.fixture
    def repositorio(self):
        return ParticipantesEnMemoria()


class TestEnfrentamientosEnMemoria(ContratoDeEnfrentamientos):
    @pytest.fixture
    def repositorio(self):
        return EnfrentamientosEnMemoria()


class TestConcesionesEnMemoria(ContratoDeConcesiones):
    @pytest.fixture
    def repositorio(self):
        return ConcesionesEnMemoria()



class TestConstruccionConDatosIniciales:
    """Los repositorios en memoria aceptan un estado de partida, que es lo que
    hace legibles los tests de casos de uso."""

    def test_competiciones(self):
        repo = CompeticionesEnMemoria([competicion("c1"), competicion("c2")])
        assert len(repo.listar()) == 2

    def test_participantes(self):
        repo = ParticipantesEnMemoria([participante("p1"), participante("p2")])
        assert len(repo.de_competicion("c1")) == 2


# ── Paridad de puertos ────────────────────────────────────────────────────────
# Sin red ni credenciales: inspecciona que cada Protocol en aplicacion/puertos.py
# tenga implementaciones en memoria y Supabase con la MISMA firma.
# Se ejecuta siempre (no requiere credenciales).


class TestParidadDePuertos:
    """Verifica que cada puerto (Protocol) se implementa en memoria y Supabase
    con la misma firma. Si falta un método o la firma cambia, el test falla."""

    @staticmethod
    def _metodos_protocol(nombre_protocol: str) -> dict[str, inspect.Signature]:
        """Extrae los métodos públicos de un Protocol por su nombre de clase."""
        from itc_deporte.aplicacion import puertos
        protocol = getattr(puertos, nombre_protocol)
        return {
            nombre: inspect.signature(getattr(protocol, nombre))
            for nombre in dir(protocol)
            if not nombre.startswith("_") and callable(getattr(protocol, nombre))
        }

    @staticmethod
    def _metodos_clase(clase) -> dict[str, inspect.Signature]:
        """Extrae los métodos públicos de una clase concreta."""
        return {
            nombre: inspect.signature(getattr(clase, nombre))
            for nombre in dir(clase)
            if not nombre.startswith("_") and callable(getattr(clase, nombre))
        }

    def test_competiciones_memoria(self):
        from itc_deporte.infraestructura.memoria import CompeticionesEnMemoria
        from itc_deporte.aplicacion.puertos import RepositorioDeCompeticiones

        esperados = self._metodos_protocol("RepositorioDeCompeticiones")
        reales = self._metodos_clase(CompeticionesEnMemoria)
        self._assert_paridad("CompeticionesEnMemoria", esperados, reales)

    def test_competiciones_supabase(self):
        from itc_deporte.infraestructura.supabase.repositorios import (
            CompeticionesSupabase,
        )
        from itc_deporte.aplicacion.puertos import RepositorioDeCompeticiones

        esperados = self._metodos_protocol("RepositorioDeCompeticiones")
        reales = self._metodos_clase(CompeticionesSupabase)
        self._assert_paridad("CompeticionesSupabase", esperados, reales)

    def test_participantes_memoria(self):
        from itc_deporte.infraestructura.memoria import ParticipantesEnMemoria
        from itc_deporte.aplicacion.puertos import RepositorioDeParticipantes

        esperados = self._metodos_protocol("RepositorioDeParticipantes")
        reales = self._metodos_clase(ParticipantesEnMemoria)
        self._assert_paridad("ParticipantesEnMemoria", esperados, reales)

    def test_participantes_supabase(self):
        from itc_deporte.infraestructura.supabase.repositorios import (
            ParticipantesSupabase,
        )
        from itc_deporte.aplicacion.puertos import RepositorioDeParticipantes

        esperados = self._metodos_protocol("RepositorioDeParticipantes")
        reales = self._metodos_clase(ParticipantesSupabase)
        self._assert_paridad("ParticipantesSupabase", esperados, reales)

    def test_enfrentamientos_memoria(self):
        from itc_deporte.infraestructura.memoria import EnfrentamientosEnMemoria
        from itc_deporte.aplicacion.puertos import RepositorioDeEnfrentamientos

        esperados = self._metodos_protocol("RepositorioDeEnfrentamientos")
        reales = self._metodos_clase(EnfrentamientosEnMemoria)
        self._assert_paridad("EnfrentamientosEnMemoria", esperados, reales)

    def test_enfrentamientos_supabase(self):
        from itc_deporte.infraestructura.supabase.repositorios import (
            EnfrentamientosSupabase,
        )
        from itc_deporte.aplicacion.puertos import RepositorioDeEnfrentamientos

        esperados = self._metodos_protocol("RepositorioDeEnfrentamientos")
        reales = self._metodos_clase(EnfrentamientosSupabase)
        self._assert_paridad("EnfrentamientosSupabase", esperados, reales)

    def test_concesiones_memoria(self):
        from itc_deporte.infraestructura.autenticacion import ConcesionesEnMemoria
        from itc_deporte.aplicacion.puertos import RepositorioDeConcesiones

        esperados = self._metodos_protocol("RepositorioDeConcesiones")
        reales = self._metodos_clase(ConcesionesEnMemoria)
        self._assert_paridad("ConcesionesEnMemoria", esperados, reales)

    def test_concesiones_supabase(self):
        from itc_deporte.infraestructura.supabase.repositorios import (
            ConcesionesSupabase,
        )
        from itc_deporte.aplicacion.puertos import RepositorioDeConcesiones

        esperados = self._metodos_protocol("RepositorioDeConcesiones")
        reales = self._metodos_clase(ConcesionesSupabase)
        self._assert_paridad("ConcesionesSupabase", esperados, reales)

    def _assert_paridad(
        self,
        nombre_adaptador: str,
        esperados: dict[str, inspect.Signature],
        reales: dict[str, inspect.Signature],
    ) -> None:
        """Falla si falta algún método del puerto o la firma difiere."""
        faltantes = set(esperados) - set(reales)
        assert not faltantes, (
            f"{nombre_adaptador}: faltan métodos del puerto: {sorted(faltantes)}"
        )
        # Verificar firma de cada método requerido
        for nombre, firma_esperada in esperados.items():
            firma_real = reales[nombre]
            # Comparar parámetros (ignorar 'self' y tipos que puedan diferir en adaptadores)
            params_esperados = tuple(
                p for p in firma_esperada.parameters.values() if p.name != "self"
            )
            params_reales = tuple(
                p for p in firma_real.parameters.values() if p.name != "self"
            )
            # Permitir que el adaptador acepte *args/**kwargs adicionales
            assert len(params_reales) >= len(params_esperados), (
                f"{nombre_adaptador}.{nombre}: firma incompatible "
                f"(esperado {len(params_esperados)} params, tiene {len(params_reales)})"
            )
            for p_esp, p_real in zip(params_esperados, params_reales):
                assert p_esp.name == p_real.name, (
                    f"{nombre_adaptador}.{nombre}: parámetro {p_esp.name!r} "
                    f"vs {p_real.name!r}"
                )
