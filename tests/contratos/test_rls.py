"""El comportamiento de las políticas RLS.

El resto de la suite de Supabase corre con `service_role`, que **salta RLS por
completo**. Que esos 42 tests pasen no dice absolutamente nada sobre si las
políticas permiten o niegan lo que deben: solo que el adaptador habla bien con
PostgREST.

Esto es lo único que comprueba la segunda línea de defensa, y por eso necesita
una credencial más: la clave `anon`, que es la que llevaría un navegador.

    SUPABASE_URL=... SUPABASE_KEY=<service_role> SUPABASE_ANON_KEY=<anon> \\
        pytest -m supabase

Sin `SUPABASE_ANON_KEY` se salta, y entonces las políticas quedan sin verificar
—que es exactamente lo que había antes de este fichero.
"""
from __future__ import annotations

import os
import uuid

import pytest

pytestmark = pytest.mark.supabase


@pytest.fixture(scope="module")
def admin(crear_cliente_supabase):
    """Cliente con `service_role`: escribe saltándose RLS. Prepara el terreno."""
    return crear_cliente_supabase("SUPABASE_KEY")


@pytest.fixture(scope="module")
def anonimo(crear_cliente_supabase):
    """Cliente con la clave `anon`: sujeto a RLS, como un visitante.

    Sin `SUPABASE_ANON_KEY` esto se salta, y entonces las políticas quedan sin
    comprobar: `service_role` las ignora.
    """
    if not os.getenv("SUPABASE_ANON_KEY"):
        pytest.skip(
            "Falta SUPABASE_ANON_KEY. Sin ella no se puede comprobar RLS: "
            "la clave service_role salta las políticas."
        )
    return crear_cliente_supabase("SUPABASE_ANON_KEY")


@pytest.fixture(scope="module")
def registrador_a(crear_cliente_supabase, admin):
    """Usuario real con rol registrador en competición A."""
    correo = f"registrador-a-{uuid.uuid4().hex[:8]}@itc.test"
    # Crear usuario en Supabase Auth
    creado = admin.auth.admin.create_user(
        {"email": correo, "password": "registrador-1234", "email_confirm": True}
    )
    user_id = str(creado.user.id)

    # Conceder rol de registrador en competición A
    admin.table("concesiones").insert({
        "usuario_id": user_id,
        "rol": "registrador",
        "competicion_id": "comp-a",
    }).execute()

    # Crear cliente autenticado como este usuario
    cliente = crear_cliente_supabase("SUPABASE_ANON_KEY")
    cliente.auth.sign_in_with_password({"email": correo, "password": "registrador-1234"})
    return cliente, user_id


@pytest.fixture(scope="module")
def registrador_b(crear_cliente_supabase, admin):
    """Usuario real con rol registrador en competición B (distinta de A)."""
    correo = f"registrador-b-{uuid.uuid4().hex[:8]}@itc.test"
    creado = admin.auth.admin.create_user(
        {"email": correo, "password": "registrador-1234", "email_confirm": True}
    )
    user_id = str(creado.user.id)

    admin.table("concesiones").insert({
        "usuario_id": user_id,
        "rol": "registrador",
        "competicion_id": "comp-b",
    }).execute()

    cliente = crear_cliente_supabase("SUPABASE_ANON_KEY")
    cliente.auth.sign_in_with_password({"email": correo, "password": "registrador-1234"})
    return cliente, user_id


@pytest.fixture(scope="module")
def competicion_a(admin):
    """Competición A creada por admin, registrador A tiene concesión."""
    from itc_deporte.domain.competicion import Competicion, Deporte
    from itc_deporte.infraestructura.supabase.repositorios import CompeticionesSupabase

    repo = CompeticionesSupabase(admin)
    repo.guardar(Competicion(
        id="comp-a",
        nombre="Competición A",
        deporte=Deporte("microfutbol", "Microfútbol", "⚽"),
    ))
    yield "comp-a"
    admin.table("competiciones").delete().eq("id", "comp-a").execute()


@pytest.fixture(scope="module")
def competicion_b(admin):
    """Competición B creada por admin, registrador B tiene concesión."""
    from itc_deporte.domain.competicion import Competicion, Deporte
    from itc_deporte.infraestructura.supabase.repositorios import CompeticionesSupabase

    repo = CompeticionesSupabase(admin)
    repo.guardar(Competicion(
        id="comp-b",
        nombre="Competición B",
        deporte=Deporte("baloncesto", "Baloncesto", "🏀"),
    ))
    yield "comp-b"
    admin.table("competiciones").delete().eq("id", "comp-b").execute()


@pytest.fixture
def competicion_de_prueba(admin):
    """Una competición creada con service_role, para que el anónimo la lea."""
    from itc_deporte.domain.competicion import Competicion, Deporte
    from itc_deporte.infraestructura.supabase.repositorios import CompeticionesSupabase

    repo = CompeticionesSupabase(admin)
    repo.guardar(Competicion(
        id="rls-prueba",
        nombre="Prueba de RLS",
        deporte=Deporte("microfutbol", "Microfútbol", "⚽"),
    ))
    yield "rls-prueba"
    admin.table("competiciones").delete().eq("id", "rls-prueba").execute()


def escribir(cliente, tabla, fila):
    """Intenta insertar y dice si RLS lo dejó pasar."""
    from postgrest.exceptions import APIError

    try:
        cliente.table(tabla).insert(fila).execute()
        return True
    except APIError:
        return False


def actualizar(cliente, tabla, fila, filtro):
    """Intenta actualizar y dice si RLS lo dejó pasar."""
    from postgrest.exceptions import APIError

    try:
        cliente.table(tabla).update(fila).match(filtro).execute()
        return True
    except APIError:
        return False


def borrar(cliente, tabla, filtro):
    """Intenta borrar y dice si RLS lo dejó pasar."""
    from postgrest.exceptions import APIError

    try:
        cliente.table(tabla).delete().match(filtro).execute()
        return True
    except APIError:
        return False


class TestLeerEsPublico:
    """Un visitante consulta tablas, resultados y cuadros sin identificarse."""

    def test_el_anonimo_lee_competiciones(self, anonimo, competicion_de_prueba):
        respuesta = (
            anonimo.table("competiciones")
            .select("*")
            .eq("id", competicion_de_prueba)
            .execute()
        )
        assert len(respuesta.data) == 1

    @pytest.mark.parametrize(
        "tabla",
        ["deportes", "competiciones", "participantes", "enfrentamientos", "marcadores"],
    )
    def test_el_anonimo_lee_todas_las_tablas_publicas(self, anonimo, tabla):
        anonimo.table(tabla).select("*").limit(1).execute()


class TestEscribirExigeConcesion:
    """La segunda línea: si alguien alcanzara la API saltándose la aplicación."""

    def test_el_anonimo_no_crea_competiciones(self, anonimo):
        assert not escribir(
            anonimo,
            "competiciones",
            {"id": "colada", "nombre": "Colada", "deporte_id": "microfutbol"},
        )

    def test_el_anonimo_no_crea_deportes(self, anonimo):
        assert not escribir(anonimo, "deportes", {"id": "colado", "nombre": "Colado"})

    def test_el_anonimo_no_inscribe_participantes(self, anonimo, competicion_de_prueba):
        assert not escribir(
            anonimo,
            "participantes",
            {
                "id": "colado",
                "competicion_id": competicion_de_prueba,
                "nombre": "Colado",
            },
        )

    def test_el_anonimo_no_registra_resultados(self, anonimo):
        assert not escribir(
            anonimo,
            "marcadores",
            {
                "enfrentamiento_id": "cualquiera",
                "total_local": 9,
                "total_visitante": 0,
            },
        )

    def test_el_anonimo_no_se_hace_administrador(self, anonimo):
        """El ataque que más importa cortar."""
        assert not escribir(
            anonimo,
            "concesiones",
            {
                "usuario_id": "00000000-0000-0000-0000-000000000000",
                "rol": "admin",
                "competicion_id": None,
            },
        )

    def test_el_anonimo_no_ve_las_concesiones_de_otros(self, anonimo):
        """La política solo deja ver las propias, y un anónimo no tiene."""
        respuesta = anonimo.table("concesiones").select("*").execute()
        assert respuesta.data == []


class TestCrearCompeticionSigueExigiendoConcesion:
    """`competiciones` y `fases` admiten ahora un `insert` de quien sea
    registrador de algo. La parte que hay que comprobar es la otra: que sin
    concesión alguna sigue cerrado."""

    def test_el_anonimo_no_crea_fases(self, anonimo, competicion_de_prueba):
        assert not escribir(
            anonimo,
            "fases",
            {
                "id": "colada",
                "competicion_id": competicion_de_prueba,
                "tipo": "grupos",
                "nombre": "Colada",
                "orden": 0,
            },
        )

    def test_el_anonimo_no_se_hace_registrador(self, anonimo, competicion_de_prueba):
        """La política de «quedarse con la que uno crea» exige `es_registrador()`,
        justo para que nadie se otorgue la primera concesión a sí mismo."""
        assert not escribir(
            anonimo,
            "concesiones",
            {
                "usuario_id": "00000000-0000-0000-0000-000000000000",
                "rol": "registrador",
                "competicion_id": competicion_de_prueba,
            },
        )

    def test_el_anonimo_no_crea_divisiones(self, anonimo, competicion_de_prueba):
        """Dejaron de ser «solo admin» para que un registrador pueda inscribir
        con el curso; sin concesión siguen cerradas."""
        assert not escribir(
            anonimo,
            "divisiones",
            {"id": "601", "competicion_id": competicion_de_prueba, "nombre": "601"},
        )


class TestLasFuncionesDeApoyo:
    def test_es_admin_dice_que_no_para_un_anonimo(self, anonimo):
        assert anonimo.rpc("es_admin", {}).execute().data is False

    def test_puede_registrar_dice_que_no_para_un_anonimo(self, anonimo):
        respuesta = anonimo.rpc("puede_registrar", {"comp": "rls-prueba"}).execute()
        assert respuesta.data is False

    def test_es_registrador_dice_que_no_para_un_anonimo(self, anonimo):
        assert anonimo.rpc("es_registrador", {}).execute().data is False


# ── HIPÓTESIS DE ESCALADA DE PRIVILEGIOS ────────────────────────────────────

class TestH1_ConcesionesRegistradorAjeno:
    """H1: Un registrador puede concederse registrador sobre una competición AJENA.

    La política "quedarse con la que uno crea" exige:
    - usuario_id = auth.uid()
    - rol = 'registrador'
    - competicion_id is not null
    - es_registrador()

    NO exige que esa competición la haya creado quien pide la concesión.
    """

    def test_registrador_a_no_puede_crear_concesion_en_competicion_b(
        self, registrador_a, competicion_b
    ):
        """Registrador de A intenta darse permiso en competición B (ajena)."""
        cliente, user_id = registrador_a
        # El registrador de A ya es registrador (en A), así que es_registrador() = true
        # Intenta insertar una concesión para sí mismo en comp-b
        assert not escribir(
            cliente,
            "concesiones",
            {
                "usuario_id": user_id,
                "rol": "registrador",
                "competicion_id": competicion_b,
            },
        ), (
            "H1 CONFIRMADA: Un registrador de A puede concederse registrador en B. "
            "La política no verifica que la competición la haya creado él."
        )


class TestH2_FasesEnCompeticionAjena:
    """H2: Un registrador puede insertar fases en una competición AJENA.

    La política "crear la propia" en `fases` solo exige `es_registrador()`.
    No verifica que la competición pertenezca al registrador.
    """

    def test_registrador_a_no_puede_crear_fase_en_competicion_b(
        self, registrador_a, competicion_b
    ):
        """Registrador de A intenta crear una fase en competición B (ajena)."""
        cliente, _ = registrador_a
        assert not escribir(
            cliente,
            "fases",
            {
                "id": "fase-colada",
                "competicion_id": competicion_b,
                "tipo": "grupos",
                "nombre": "Fase colada",
                "orden": 0,
            },
        ), (
            "H2 CONFIRMADA: Un registrador de A puede insertar fases en B. "
            "La política no verifica que la competición le pertenezca."
        )


class TestH3_CompeticionesIdDuplicado:
    """H3: Un registrador puede crear una competición con un `id` que ya exista.

    La política "crear la propia" en `competiciones` solo exige `es_registrador()`.
    El repositorio hace upsert, así que si el id ya existe, lo actualiza.
    """

    def test_registrador_no_puede_crear_competicion_con_id_existente(
        self, registrador_a, competicion_a
    ):
        """Registrador intenta crear una competición con id que ya existe (comp-a)."""
        cliente, _ = registrador_a
        # El id "comp-a" ya existe en la base
        # La política permite insert si es_registrador() = true
        # Pero la PK lo impide - verificamos que RLS no lo permite saltar
        # Nota: el upsert del repositorio es otra vía, aquí probamos INSERT directo
        from postgrest.exceptions import APIError
        try:
            cliente.table("competiciones").insert({
                "id": competicion_a,  # id existente
                "nombre": "Intento de duplicado",
                "deporte_id": "microfutbol",
            }).execute()
            # Si llega aquí, el INSERT pasó - pero la PK debería haberlo bloqueado
            # Verificamos que fue RLS y no PK
            pytest.fail("El INSERT pasó (inesperado: la PK debería bloquearlo)")
        except APIError as e:
            # El error puede ser por PK o por RLS
            # Si es por RLS, el mensaje contiene "policy"
            if "policy" in str(e).lower() or "rls" in str(e).lower():
                # Bloqueado por RLS - correcto
                pass
            elif "duplicate key" in str(e).lower() or "unique" in str(e).lower():
                # Bloqueado por PK - también correcto, pero no prueba RLS
                pass
            else:
                raise
