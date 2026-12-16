"""Las vistas. Piden, no deciden.

Cada acción es una llamada a un servicio. Los permisos no se comprueban aquí:
se comprueban en `aplicacion/`, y aquí solo se atrapa `PermisoDenegado` para
mostrarlo. Esconder un botón es cortesía con el usuario, no seguridad —el
sistema anterior confundía las dos cosas.
"""

from __future__ import annotations

import datetime as dt
import unicodedata
from dataclasses import replace

import streamlit as st

from ..aplicacion.errores import ErrorDeAplicacion
from ..aplicacion.permisos import Accion, Identidad
from ..domain.calendario import Calendario
from ..domain.competicion import (
    Competicion,
    EstadoCompeticion,
    FaseDeGrupos,
    FaseEliminatoria,
    Torneo,
)
from ..domain.reglas.catalogo import (
    DEPORTES,
    PUNTUACIONES,
    DeporteDelCatalogo,
    crear_puntuacion,
    parametros_de,
)
from ..domain.reglas.fixture import ConfigFixture
from ..domain.enfrentamiento import Marcador
from ..domain.errores import ErrorDeDominio
from ..domain.motor.bracket import nombre_de_ronda
from ..infraestructura.supabase.auth import LimiteDeInvitaciones
from . import tema
from .composicion import ERRORES_DE_RED


def _ejecutar(
    accion, *args, exito: str = "Hecho.", cargando: str = "Procesando...", **kwargs
) -> bool:
    """Llama a un servicio y traduce sus errores a mensajes.

    Los tipos que puede lanzar el sistema tienen significados distintos y
    merecen mensajes distintos: sin permiso, operación improcedente, dato
    incoherente, o sencillamente la red.

    Quien llama **no debe** rehacer la página tras un acierto: Streamlit ya la
    redibuja al enviar un formulario o pulsar un botón, y un `st.rerun()`
    adicional borra este aviso en el mismo instante en que aparece, con lo que
    la acción parece no haber hecho nada.
    """
    try:
        with st.spinner(cargando):
            accion(*args, **kwargs)
    except PermissionError as error:
        st.error(f"🔒 {error}")
        return False
    except LimiteDeInvitaciones as error:
        # Es una cuota del proveedor, no un dato inválido: conviene decirlo
        # con claridad y sin el tono de "operación improcedente".
        st.warning(str(error), icon="✉️")
        return False
    except ErrorDeAplicacion as error:
        st.warning(str(error))
        return False
    except ErrorDeDominio as error:
        st.warning(str(error))
        return False
    except ERRORES_DE_RED:
        # El transporte ya reintentó, así que esto es la red caída de verdad.
        # No se sabe si la escritura llegó; repetirla es inocuo porque todas
        # son idempotentes, y por eso se puede pedir sin más.
        st.error(
            "Se perdió la conexión con la base de datos. Vuelve a intentarlo.",
            icon="🔌",
        )
        return False
    st.success(exito, icon="✅")
    return True


# ── Consulta ───────────────────────────────────────────────────────────────


def _pintar_clasificacion(filas, nombres, cursos=None, cupos: int = 0) -> None:
    tema.tabla(filas, nombres, cursos, cupos)


def _calcular(consulta, *args):
    """Una tabla, o `None` si algún resultado guardado la hace incalculable.

    La segunda línea del mismo fallo: registrar ya rechaza un marcador que las
    reglas no admiten, pero eso no arregla lo que se guardó antes de que lo
    rechazara. Con un 2-2 dentro de una competición por sets, calcular la tabla
    lanza, y sin esto la pestaña entera quedaba en pantalla de error —sin
    decir qué pasaba ni desde dónde corregirlo.
    """
    try:
        return consulta(*args)
    except ErrorDeDominio as error:
        st.error(
            "No se puede calcular la tabla: hay un resultado guardado que las "
            f"reglas de esta competición no admiten.\n\n{error}\n\n"
            "Corrígelo desde la pestaña **Calendario**.",
            icon="⚠️",
        )
        return None


def tabla_de_posiciones(servicios, competicion, fase) -> None:
    """Una tabla por grupo cuando los hay; si no, una sola de toda la fase.

    Con grupos, una única tabla mezcla equipos que no se han enfrentado y
    ordena por puntos a quienes juegan torneos distintos. `de_grupo` existía
    para esto y no lo llamaba nadie.
    """
    inscritos = servicios.inscripciones.inscritos(competicion.id)
    nombres = {p.id: p.nombre for p in inscritos}
    cursos = {p.id: p.division_id for p in inscritos if p.division_id}
    cupos = next(
        (f.cupos for f in competicion.fases_ordenadas if isinstance(f, FaseEliminatoria)),
        0,
    )
    grupos = getattr(fase, "grupos", ())

    if grupos:
        for grupo in grupos:
            tema.seccion(grupo.nombre or grupo.id)
            filas = _calcular(
                servicios.clasificacion.de_grupo, competicion.id, fase.id, grupo.id
            )
            if filas is None:
                return
            if filas:
                _resumen_clasificacion(filas, nombres)
                _pintar_clasificacion(filas, nombres, cursos)
            else:
                st.caption("Este grupo todavía no tiene participantes.")
        return

    filas = _calcular(servicios.clasificacion.de_fase, competicion.id, fase.id)
    if filas is None:
        return
    if not filas:
        st.info("Todavía no hay participantes inscritos.")
        return
    _resumen_clasificacion(filas, nombres)
    _pintar_clasificacion(filas, nombres, cursos, cupos)


def _resumen_clasificacion(filas, nombres: dict[str, str]) -> None:
    """Resumen compacto para leer la tabla rápido (especialmente en móvil)."""
    jugados = sum(f.jugados for f in filas) // 2
    a_favor = sum(f.a_favor for f in filas)
    c1, c2, c3 = st.columns(3)
    c1.metric("Equipos", len(filas))
    c2.metric("Partidos jugados", jugados)
    # Genérico a propósito: son goles en fútbol, sets en voleibol, carreras en
    # béisbol. La etiqueta no puede prometer un deporte concreto.
    c3.metric("A favor", a_favor)
    if not jugados:
        # Sin partidos no hay líder: nombrar al primero de la tabla sería
        # inventarse un puesto que nadie ha ganado todavía.
        st.caption("Todavía no se ha jugado ningún partido: la tabla está en cero.")
        return
    lider = filas[0]
    nombre_lider = nombres.get(lider.participante_id, str(lider.participante_id))
    st.caption(
        f"Líder actual: {nombre_lider} · {lider.puntos} pts · DG {lider.diferencia:+d}"
    )


def _nombre_de_equipo(nombres: dict[str, str], participante_id) -> str:
    return nombres.get(participante_id, str(participante_id))


def calendario(servicios, competicion, fase, actor: Identidad) -> None:
    partidos = servicios.resultados.de_fase(fase.id)
    if not partidos:
        st.info("Esta fase todavía no se ha sorteado.")
        return

    nombres = {
        p.id: p.nombre for p in servicios.inscripciones.inscritos(competicion.id)
    }
    deporte_id = competicion.deporte.id
    puede = servicios.politica.puede(
        actor, Accion.REGISTRAR_RESULTADO, competicion.id, deporte_id
    )

    por_jornada: dict[int, list] = {}
    for partido in partidos:
        por_jornada.setdefault(partido.jornada or 0, []).append(partido)

    jornadas = sorted(por_jornada)
    totales = len(partidos)
    jugados = sum(1 for p in partidos if p.marcador is not None)
    pendientes = totales - jugados
    c1, c2, c3 = st.columns(3)
    c1.metric("Partidos", totales)
    c2.metric("Jugados", jugados)
    c3.metric("Pendientes", pendientes)

    equipos = sorted({n for n in nombres.values()})
    filtro, estado, jornada_elegida = _filtros_calendario(
        competicion, fase, jornadas, equipos
    )
    consulta = "" if filtro == "Todos" else filtro

    mostrados = 0
    for jornada in jornadas:
        if jornada_elegida != "Todas" and jornada != jornada_elegida:
            continue
        fecha = next((p.fecha for p in por_jornada[jornada] if p.fecha), None)
        etiqueta = f"Jornada {jornada}"
        if fecha:
            etiqueta += f" · {fecha.strftime('%d/%m/%Y %H:%M')}"
        visibles = []
        for partido in por_jornada[jornada]:
            local = _nombre_de_equipo(nombres, partido.local)
            visitante = _nombre_de_equipo(nombres, partido.visitante)
            if consulta and consulta != local and consulta != visitante:
                continue
            if estado == "Jugados" and partido.marcador is None:
                continue
            if estado == "Pendientes" and partido.marcador is not None:
                continue
            visibles.append((partido, local, visitante))
        if not visibles:
            continue
        # `mostrados` aún cuenta lo pintado en jornadas anteriores: la primera
        # jornada con partidos es la que se despliega.
        with st.expander(
            f"{etiqueta} · {len(visibles)} partido(s)", expanded=mostrados == 0
        ):
            for partido, local, visitante in visibles:
                _fila_de_partido(servicios, partido, local, visitante, puede, actor)
        mostrados += len(visibles)

    if consulta or estado != "Todos" or jornada_elegida != "Todas":
        # Sin esto, filtrar parece que borra partidos del torneo en vez de
        # limitar la vista: el total sigue siendo el mismo.
        st.caption(f"Mostrando {mostrados} de {totales} partidos.")
    if mostrados == 0:
        st.info("No hay partidos que coincidan con el filtro.")


def _filtros_calendario(competicion, fase, jornadas: list[int], equipos: list[str]):
    """Filtros de calendario. En móvil se apilan por columnas de Streamlit.

    La clave de cada widget incluye competición y fase: Streamlit conserva el
    estado por clave, y una clave fija arrastraría el equipo elegido en un
    torneo al calendario de otro, donde puede no existir.
    """
    sufijo = f"{competicion.id}-{fase.id}"
    c1, c2, c3 = st.columns([2, 1, 1])
    opciones_equipos = ["Todos", *equipos]
    filtro = c1.selectbox("Equipo", opciones_equipos, key=f"cal-equipo-{sufijo}")
    estado = c2.selectbox(
        "Estado", ["Todos", "Pendientes", "Jugados"], key=f"cal-estado-{sufijo}"
    )
    opciones = ["Todas", *jornadas]
    jornada = c3.selectbox(
        "Jornada",
        opciones,
        key=f"cal-jornada-{sufijo}",
        format_func=lambda j: "Todas" if j == "Todas" else f"Jornada {j}",
    )
    return filtro, estado, jornada


def _fila_de_partido(servicios, partido, local: str, visitante: str, puede_registrar, actor) -> None:
    marcador = partido.marcador
    tema.partido(local, visitante, marcador)

    if not puede_registrar:
        return

    with st.popover("Cargar marcador", width="stretch"):
        with st.form(f"res-{partido.id}"):
            izquierda, derecha = st.columns(2)
            g1 = izquierda.number_input(
                local, min_value=0, value=marcador.local if marcador else 0, step=1
            )
            g2 = derecha.number_input(
                visitante,
                min_value=0,
                value=marcador.visitante if marcador else 0,
                step=1,
            )
            if st.form_submit_button("Guardar", width="stretch"):
                if _ejecutar(
                    servicios.resultados.registrar,
                    actor,
                    partido.id,
                    Marcador(int(g1), int(g2)),
                    exito="Resultado registrado.",
                    cargando="Guardando resultado...",
                ):
                    st.rerun()


def cuadro_final(servicios, competicion, fase, actor: Identidad) -> None:
    """El cuadro que el sistema anterior nunca llegó a mostrar."""
    nombres = {
        p.id: p.nombre for p in servicios.inscripciones.inscritos(competicion.id)
    }
    deporte_id = competicion.deporte.id
    puede_generar = servicios.politica.puede(
        actor, Accion.GENERAR_CUADRO, competicion.id, deporte_id
    )
    puede_registrar = servicios.politica.puede(
        actor, Accion.REGISTRAR_RESULTADO, competicion.id, deporte_id
    )

    try:
        bracket = servicios.cuadro.actual(competicion.id, fase.id)
    except ErrorDeAplicacion:
        st.info("El cuadro final todavía no se ha generado.")
        if puede_generar:
            grupos = next(
                (f for f in competicion.fases_ordenadas if isinstance(f, FaseDeGrupos)),
                None,
            )
            if grupos and st.button("Generar cuadro con los clasificados"):
                if _ejecutar(
                    servicios.cuadro.generar,
                    actor,
                    competicion.id,
                    fase.id,
                    desde_fase=grupos.id,
                    exito="Cuadro generado.",
                ):
                    st.rerun()
        return

    campeon = bracket.campeon()
    if campeon:
        tema.campeon(nombres.get(campeon, campeon))

    inscritos = servicios.inscripciones.inscritos(competicion.id)
    cursos = {p.id: p.division_id for p in inscritos if p.division_id}
    tema.llave(bracket.rondas, nombres, nombre_de_ronda, cursos)

    if puede_registrar:
        _cargar_resultados_del_cuadro(
            servicios, competicion, fase, bracket, nombres, actor
        )
    if servicios.politica.puede(
        actor, Accion.ADMINISTRAR_COMPETICION, competicion.id, deporte_id
    ):
        _administrar_cuadro(servicios, competicion, fase, bracket, nombres, actor)


def _cargar_resultados_del_cuadro(
    servicios, competicion, fase, bracket, nombres, actor
) -> None:
    """El cuadro dibujado es de solo lectura: los marcadores se cargan aquí."""
    jugables = [c for ronda in bracket.rondas for c in ronda if c.listo]
    if not jugables:
        return
    with st.expander("Cargar o corregir resultados"):
        for casilla in jugables:
            local = nombres.get(casilla.local, casilla.local)
            visitante = nombres.get(casilla.visitante, casilla.visitante)
            marcador = casilla.marcador
            tema.partido(local, visitante, marcador)
            with st.popover("Marcador", width="stretch", key=f"pop-{casilla.ronda}-{casilla.posicion}"):
                with st.form(f"cuadro-{casilla.ronda}-{casilla.posicion}"):
                    izquierda, derecha = st.columns(2)
                    g1 = izquierda.number_input(
                        local, min_value=0, value=marcador.local if marcador else 0, step=1
                    )
                    g2 = derecha.number_input(
                        visitante,
                        min_value=0,
                        value=marcador.visitante if marcador else 0,
                        step=1,
                    )
                    if st.form_submit_button("Guardar", width="stretch"):
                        if _ejecutar(
                            servicios.cuadro.registrar,
                            actor,
                            competicion.id,
                            fase.id,
                            casilla.ronda,
                            casilla.posicion,
                            Marcador(int(g1), int(g2)),
                            exito="Resultado registrado, cuadro propagado.",
                        ):
                            st.rerun()


def _administrar_cuadro(servicios, competicion, fase, bracket, nombres, actor) -> None:
    """Editar o borrar el cuadro: solo el administrador."""
    primera = bracket.rondas[0]
    en_cuadro = [p for c in primera for p in (c.local, c.visitante) if p is not None]
    con_resultado = [c for r in bracket.rondas for c in r if c.marcador is not None]
    hay_resultados = bool(con_resultado)

    def etiqueta(c):
        local = nombres.get(c.local, c.local)
        visitante = nombres.get(c.visitante, c.visitante)
        nombre = nombre_de_ronda(len(bracket.rondas[c.ronda]))
        return f"{nombre}: {local} {c.marcador.local}-{c.marcador.visitante} {visitante}"

    with st.expander("Administrar el cuadro"):
        tema.seccion("Cambiar de sitio a dos equipos")
        if hay_resultados:
            st.caption(
                "Solo es posible antes de jugar. Borra primero los resultados "
                "del cuadro."
            )
        else:
            uno = st.selectbox(
                "Equipo", en_cuadro, format_func=lambda p: nombres.get(p, p), key="cuadro-uno"
            )
            otro = st.selectbox(
                "Intercambiar con",
                [p for p in en_cuadro if p != uno],
                format_func=lambda p: nombres.get(p, p),
                key="cuadro-otro",
            )
            if st.button("Intercambiar", key="cuadro-intercambiar"):
                if _ejecutar(
                    servicios.cuadro.intercambiar,
                    actor, competicion.id, fase.id, uno, otro,
                    exito="Equipos intercambiados.",
                ):
                    st.rerun()

        tema.seccion("Borrar un resultado")
        if not con_resultado:
            st.caption("Todavía no hay resultados en el cuadro.")
        else:
            elegida = st.selectbox(
                "Resultado", con_resultado, format_func=etiqueta, key="cuadro-resultado"
            )
            st.caption("Se quitan también los cruces que dependían de él.")
            if st.button("Borrar resultado", key="cuadro-borrar-resultado"):
                if _ejecutar(
                    servicios.cuadro.borrar_resultado,
                    actor, competicion.id, fase.id, elegida.ronda, elegida.posicion,
                    exito="Resultado borrado.",
                ):
                    st.rerun()

        tema.seccion("Eliminar el cuadro")
        st.caption("Borra el cuadro y todos sus resultados. Después se puede generar de nuevo.")
        seguro = st.checkbox("Entiendo que no se puede deshacer", key="cuadro-seguro")
        if st.button("Eliminar cuadro", key="cuadro-eliminar", disabled=not seguro):
            if _ejecutar(
                servicios.cuadro.eliminar,
                actor, competicion.id, fase.id,
                exito="Cuadro eliminado.",
            ):
                st.rerun()


def _retirar(servicios, inscritos, actor: Identidad) -> None:
    """Dar de baja a un inscrito.

    Se pedía confirmación explícita porque `retirar` borra al participante, y
    con él su rastro en los enfrentamientos ya sorteados.
    """
    with st.expander("Retirar un participante"):
        por_nombre = {p.nombre: p for p in inscritos}
        elegido = st.selectbox("Participante", list(por_nombre), key="retirar-quien")
        st.caption(
            "Retirarlo lo borra de la competición. Si ya se sorteó, sus "
            "partidos quedan sin uno de los lados."
        )
        if st.button("Retirar", key="retirar-confirmar"):
            if _ejecutar(
                servicios.inscripciones.retirar,
                actor,
                por_nombre[elegido].id,
                exito=f"{elegido} retirado.",
            ):
                st.rerun()


def _gestionar_jugadores(
    servicios, inscritos, actor: Identidad, competicion_id: str, deporte_id: str
) -> None:
    """Expander por equipo para agregar/retirar jugadores."""
    for p in inscritos:
        with st.expander(f"👥 {p.nombre} ({len(p.miembros)} jugadores)"):
            if p.miembros:
                for m in p.miembros:
                    dorsal = f" · dorsal {m.dorsal}" if m.dorsal is not None else ""
                    cols = st.columns([4, 1])
                    cols[0].write(f"• {m.nombre}{dorsal}")
                    if cols[1].button("✕", key=f"retirar-jugador-{m.id}", help="Retirar jugador"):
                        if _ejecutar(
                            servicios.jugadores.retirar,
                            actor,
                            p.id,
                            m.id,
                            exito=f"{m.nombre} retirado de {p.nombre}.",
                        ):
                            st.rerun()
            else:
                st.caption("Sin jugadores aún.")

            with st.form(f"agregar-jugador-{p.id}", clear_on_submit=True):
                cols = st.columns([3, 1, 1])
                nombre = cols[0].text_input("Nombre", key=f"jug-nombre-{p.id}")
                dorsal = cols[1].number_input("Dorsal (opcional)", min_value=0, value=0, step=1, key=f"jug-dorsal-{p.id}")
                enviado = cols[2].form_submit_button("Agregar", width="stretch")
            if enviado and nombre.strip():
                dorsal_val = dorsal if dorsal > 0 else None
                if _ejecutar(
                    servicios.jugadores.agregar,
                    actor,
                    p.id,
                    nombre.strip(),
                    dorsal_val,
                    exito=f"{nombre} agregado a {p.nombre}.",
                ):
                    st.rerun()
            elif enviado:
                st.warning("Escribe el nombre del jugador.")


def participantes(servicios, competicion, actor: Identidad) -> None:
    """Lista e inscripción.

    La tabla se reserva con un hueco y se rellena **después** del formulario.
    Streamlit ejecuta el guion de arriba abajo: si se dibujara antes, mostraría
    la lista de antes de inscribir, y quien acabara de añadir un equipo no lo
    vería hasta la siguiente interacción.
    """
    deporte_id = competicion.deporte.id
    puede = servicios.politica.puede(
        actor, Accion.INSCRIBIR_PARTICIPANTE, competicion.id, deporte_id
    )
    hueco_de_la_tabla = st.empty()

    if puede:
        with st.form("inscribir", clear_on_submit=True):
            tema.seccion("Inscribir participante")
            nombre = st.text_input("Nombre del equipo")
            division = st.text_input("División o curso", placeholder="601")
            enviado = st.form_submit_button("Inscribir")
        if enviado and nombre.strip():
            _ejecutar(
                servicios.inscripciones.inscribir,
                actor,
                competicion.id,
                f"{competicion.id}:{nombre.strip().lower().replace(' ', '-')}",
                nombre,
                division.strip() or None,
                exito=f"{nombre} inscrito.",
            )
        elif enviado:
            st.warning("Escribe el nombre del equipo.")

    inscritos = servicios.inscripciones.inscritos(competicion.id)
    with hueco_de_la_tabla.container():
        if inscritos:
            st.dataframe(
                [
                    {
                        "Equipo": p.nombre,
                        "División": p.division_id or "—",
                        "Integrantes": len(p.miembros),
                    }
                    for p in inscritos
                ],
                hide_index=True,
                width="stretch",
            )
            if puede:
                _retirar(servicios, inscritos, actor)
        else:
            st.info(
                "Todavía no hay participantes inscritos."
                + ("" if puede else " Un administrador o registrador puede añadirlos.")
            )

    # Gestión de jugadores (miembros) por equipo - fuera del hueco para no interferir con el formulario de inscripción
    puede_gestionar_jugadores = servicios.politica.puede(
        actor, Accion.GESTIONAR_JUGADORES, competicion.id, deporte_id
    )
    if puede_gestionar_jugadores and inscritos:
        _gestionar_jugadores(servicios, inscritos, actor, competicion.id, deporte_id)


# ── Administración ──────────────────────────────────────────────────────────


def _identificador(nombre: str, temporada: str) -> str:
    """Un id legible a partir del nombre. No hay pantalla que lo pida.

    Pedirle un identificador a quien crea una competición es trasladarle un
    detalle de la base. Se deriva, y si choca con otro el servicio lo dirá.
    """
    crudo = f"{nombre}-{temporada}".lower()
    limpio = "".join(c if c.isalnum() else "-" for c in unicodedata.normalize("NFKD", crudo)
                     .encode("ascii", "ignore").decode())
    return "-".join(p for p in limpio.split("-") if p) or "competicion"


#: Cómo se llaman en pantalla los parámetros de una puntuación. Las claves son
#: los campos de las reglas de `domain/reglas/puntuacion.py`; una que no esté
#: aquí se muestra con su propio nombre, así que registrar una regla nueva no
#: obliga a tocar esto para que funcione.
ETIQUETAS_DE_REGLA = {
    "victoria": "Puntos por victoria",
    "empate": "Puntos por empate",
    "derrota": "Puntos por derrota",
    "victoria_ajustada": "Victoria ajustada (p. ej. 3-2)",
    "derrota_ajustada": "Derrota ajustada (p. ej. 2-3)",
    "umbral_ajustado": "Sets del perdedor para considerarlo ajustado",
}

TITULOS_DE_PUNTUACION = {
    "victoria_derrota": "Por victoria, empate y derrota",
    "por_sets": "Por sets, sin empate posible",
}

def _elegir_deporte() -> DeporteDelCatalogo:
    """El deporte, fuera del formulario a propósito.

    Dentro de `st.form` cambiar un widget no redibuja nada hasta enviar. Con el
    selector dentro, elegir voleibol no mostraba sus reglas hasta después de
    haber intentado crear la competición, y como en ese momento los campos
    nacían vacíos, el primer intento siempre fallaba.
    """
    return st.selectbox(
        "Deporte",
        list(DEPORTES.values()),
        format_func=lambda d: f"{d.icono} {d.nombre}",
        key="nc-deporte",
    )


def _puntos_ajustables(catalogo: DeporteDelCatalogo) -> dict[str, int]:
    """Un campo por parámetro de la puntuación del deporte.

    Se derivan de la propia regla con `parametros_de`, así que una puntuación
    nueva en el catálogo aparece aquí con sus campos sin tocar la interfaz.

    La clave incluye el deporte para que cambiar de uno a otro traiga sus
    valores y no los del anterior.
    """
    por_defecto = parametros_de(catalogo.puntuacion_por_defecto())
    return {
        clave: int(
            st.number_input(
                ETIQUETAS_DE_REGLA.get(clave, clave),
                value=int(valor),
                step=1,
                key=f"nc-regla-{catalogo.id}-{clave}",
            )
        )
        for clave, valor in por_defecto.items()
    }


def nueva_competicion(servicios, actor: Identidad) -> None:
    """Crear una competición: el camino que no existía.

    `ServicioDeCompeticiones.crear` llevaba desde su commit sin que nada lo
    invocara. No se notaba porque las pruebas de interfaz corrían sobre
    competiciones ya sembradas, así que sobre una base vacía —producción recién
    montada— un administrador se quedaba sin salida.

    Las fases se piden aquí porque `crear` recibe la competición entera y no
    hay operación para añadirlas después.

    Las **reglas** se piden aquí por el mismo motivo: no hay operación para
    cambiarlas después, y sin este formulario toda competición nacía con el
    3/1/0 del fútbol aunque fuera de voleibol.
    """
    if not servicios.politica.puede(actor, Accion.CREAR_COMPETICION):
        return

    tema.seccion("Nueva competición")
    catalogo = _elegir_deporte()

    with st.form("nueva-competicion"):
        nombre = st.text_input("Nombre", placeholder="Intercursos — Microfútbol")
        temporada = st.text_input("Temporada", value=str(dt.date.today().year))
        # Por defecto, el torneo que se está mirando: quien crea desde
        # Intercolegiados casi seguro quiere una de Intercolegiados.
        torneo = st.selectbox(
            "Torneo",
            list(Torneo),
            index=1 if st.session_state.get("vista") == "intercolegiados" else 0,
            format_func=lambda t: {
                Torneo.INTERCURSOS: "Intercursos",
                Torneo.INTERCOLEGIADOS: "Intercolegiados",
            }[t],
        )

        st.caption(
            f"Reglas de {catalogo.nombre}. Se guardan con la competición y son "
            "las que ordenan su tabla."
        )
        puntos = _puntos_ajustables(catalogo)
        st.caption("Desempate: " + " → ".join(catalogo.desempate).replace("_", " "))

        st.caption("Fases. Una competición sin fases se crea igual, pero no se puede sortear.")
        hay_grupos = st.checkbox("Fase de grupos", value=True)
        jornadas = st.number_input(
            "Jornadas (0 = todas las que salgan)", min_value=0, max_value=99, value=0
        )
        hay_eliminatoria = st.checkbox("Fase eliminatoria", value=True)
        cupos = st.number_input("Cupos al cuadro", min_value=2, max_value=64, value=8)

        columnas = st.columns(2)
        dia = columnas[0].selectbox(
            "Día de juego",
            range(7),
            index=5,
            format_func=lambda d: (
                "lunes martes miércoles jueves viernes sábado domingo".split()[d]
            ),
        )
        hora = columnas[1].time_input("Hora", value=dt.time(15, 0))

        if not st.form_submit_button("Crear competición"):
            return
        if not nombre.strip():
            st.warning("La competición necesita un nombre.")
            return

        id_ = _identificador(nombre, temporada)
        fases = []
        if hay_grupos:
            fases.append(
                FaseDeGrupos(
                    f"{id_}:0",
                    "Fase de grupos",
                    0,
                    config_fixture=ConfigFixture(
                        jornadas_forzadas=int(jornadas) or None
                    ),
                )
            )
        if hay_eliminatoria:
            fases.append(
                FaseEliminatoria(
                    f"{id_}:{len(fases)}",
                    "Eliminación directa",
                    len(fases),
                    fixture="eliminacion_directa",
                    cupos=int(cupos),
                )
            )

        def dar_de_alta() -> None:
            """Armar las reglas puede fallar —un 1/2/0 no es puntuación válida—,
            así que va dentro de lo que `_ejecutar` vigila."""
            reglas = catalogo.reglas(crear_puntuacion(catalogo.puntuacion, puntos))
            servicios.competiciones.crear(
                actor,
                Competicion(
                    id=id_,
                    nombre=nombre.strip(),
                    deporte=catalogo.deporte(),
                    temporada=temporada.strip() or None,
                    fases=tuple(fases),
                    reglas=reglas,
                    calendario=Calendario(dia_de_la_semana=int(dia), hora=hora),
                    torneo=torneo,
                ),
            )

        _ejecutar(dar_de_alta, exito=f"Competición {nombre.strip()!r} creada.")


def estado_de_competicion(servicios, competicion, actor: Identidad) -> None:
    """Mover la competición entre Borrador, En curso y Finalizada.

    `cambiar_estado` era el segundo servicio sin quien lo llamara: una
    competición nacía en Borrador y ahí se quedaba para siempre.
    """
    deporte_id = competicion.deporte.id
    if not servicios.politica.puede(
        actor, Accion.ADMINISTRAR_COMPETICION, competicion.id, deporte_id
    ):
        return

    tema.seccion("Estado")
    estados = list(EstadoCompeticion)
    elegido = st.selectbox(
        "Estado de la competición",
        estados,
        index=estados.index(competicion.estado),
        format_func=lambda e: e.value,
    )
    if elegido is competicion.estado:
        return
    if st.button(f"Pasar a {elegido.value}"):
        if _ejecutar(
            servicios.competiciones.cambiar_estado,
            actor,
            competicion.id,
            elegido,
            exito=f"La competición pasó a {elegido.value}.",
        ):
            st.rerun()


def sorteo(servicios, competicion, fase, actor: Identidad) -> None:
    deporte_id = competicion.deporte.id
    if not servicios.politica.puede(actor, Accion.SORTEAR, competicion.id, deporte_id):
        return
    tema.seccion("Sorteo")
    ya_hay = bool(servicios.resultados.de_fase(fase.id))
    if ya_hay:
        st.caption("Volver a sortear descarta el calendario actual por completo.")
    desde = st.date_input("Primera jornada a partir de", value=dt.date.today())
    if st.button("Sortear" if not ya_hay else "Rehacer el sorteo"):
        if _ejecutar(
            servicios.sorteo.sortear,
            actor,
            competicion.id,
            fase.id,
            desde=desde,
            exito="Calendario generado.",
        ):
            st.rerun()


def panel_de_registradores(servicios, actor: Identidad) -> None:
    """Panel global de registradores por deporte (solo admin).

    Muestra los registradores organizados por deporte (microfutbol, baloncesto,
    voleyball, balonmano). Solo el admin puede ver y usar este panel.
    """
    if not servicios.politica.puede(actor, Accion.GESTIONAR_REGISTRADORES):
        return

    from itc_deporte.domain.reglas.catalogo import DEPORTES

    tema.seccion("Registradores por deporte")
    st.caption(
        "Un registrador está vinculado a un deporte (microfutbol, baloncesto, "
        "voleyball, balonmano) y tiene acceso a TODAS las competiciones de ese "
        "deporte (Intercursos e Intercolegiados). Solo el admin puede gestionar "
        "registradores."
    )

    todos = servicios.registradores.listar_todos()  # usa de_deporte internamente
    for deporte_id, deportes_info in DEPORTES.items():
        registradores = todos.get(deporte_id, ())
        with st.expander(f"{deportes_info.icono} {deportes_info.nombre}", expanded=True):
            if registradores:
                for reg in registradores:
                    columnas = st.columns([6, 2])
                    columnas[0].markdown(f"**{reg.etiqueta}**")
                    if columnas[1].button("Revocar", key=f"rev-{reg.usuario_id}-{deporte_id}"):
                        if _ejecutar(
                            servicios.registradores.revocar,
                            actor,
                            deporte_id,
                            reg.usuario_id,
                            exito=f"Permiso revocado a {reg.etiqueta}.",
                        ):
                            st.rerun()
            else:
                st.caption("Sin registradores aún.")

            with st.form(f"otorgar-{deporte_id}", clear_on_submit=True):
                correo = st.text_input("Correo de la persona", key=f"correo-{deporte_id}")
                st.caption(
                    "Si no tiene cuenta se le enviará una invitación. El proveedor "
                    "limita cuántos correos se mandan por hora."
                )
                if st.form_submit_button("Conceder", key=f"conceder-{deporte_id}") and correo.strip():
                    if _ejecutar(
                        servicios.registradores.otorgar_por_email,
                        actor,
                        deporte_id,
                        correo,
                        exito=f"Permiso concedido a {correo} en {deportes_info.nombre}.",
                    ):
                        st.rerun()
