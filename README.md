# 🏆 ITC DEPORTES

<div align="center">

**TODO EL INTERCURSOS, EN UN SOLO LUGAR.**

Tablas, calendarios y cuadros finales de la ETITC. Sin preguntarle a nadie quién ganó el sábado.

<a href="https://itc-deportes.streamlit.app/">
  <img src="https://img.shields.io/badge/Abrir_la_app-itc--deportes.streamlit.app-C9A227?style=for-the-badge&logo=streamlit&logoColor=0C0C0C&labelColor=0C0C0C" alt="Abrir la aplicación">
</a>

<br>

![Estado de la app](https://img.shields.io/website?url=https%3A%2F%2Fitc-deportes.streamlit.app&style=flat-square&label=app&up_message=en%20cancha&down_message=en%20el%20vestuario&up_color=3FCF8E&down_color=red&labelColor=0C0C0C)
![Tests](https://img.shields.io/github/actions/workflow/status/JDVB-bit/itc-deporte/tests.yml?style=flat-square&label=tests&labelColor=0C0C0C)
![Último commit](https://img.shields.io/github/last-commit/JDVB-bit/itc-deporte?style=flat-square&color=C9A227&labelColor=0C0C0C)
![Issues](https://img.shields.io/github/issues/JDVB-bit/itc-deporte?style=flat-square&color=C9A227&labelColor=0C0C0C)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white&labelColor=0C0C0C)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white&labelColor=0C0C0C)
![Supabase](https://img.shields.io/badge/Supabase-3FCF8E?style=flat-square&logo=supabase&logoColor=white&labelColor=0C0C0C)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white&labelColor=0C0C0C)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white&labelColor=0C0C0C)
![Arquitectura](https://img.shields.io/badge/Clean_Architecture-verificada_en_CI-C9A227?style=flat-square&labelColor=0C0C0C)

</div>

---

## ¿Qué es ITC Deportes?

En la ETITC, organizar los intercursos significa coordinar equipos, jornadas, resultados y clasificaciones. Durante mucho tiempo, buena parte de esa información podía terminar repartida entre hojas de cálculo, conversaciones y mensajes que no siempre llegaban a todos.

**ITC Deportes nace para poner orden en todo eso.**

Es una plataforma web desarrollada para la Escuela Tecnológica Instituto Técnico Central (ETITC), donde se pueden consultar y gestionar las competencias deportivas desde un mismo lugar.

Si eres estudiante, puedes entrar, elegir tu deporte y consultar cómo va tu curso. Si estás encargado de organizar una competencia, tienes herramientas para administrar equipos, realizar sorteos, registrar marcadores y hacer seguimiento a los cuadros finales.

La consulta de información está disponible sin necesidad de iniciar sesión.

## Dos torneos, una misma plataforma

ITC Deportes contempla dos modalidades de competencia:

| Torneo | Descripción |
|---|---|
| 🏫 **Intercursos** | Los cursos de la ETITC compiten entre sí. Incluye organización por grupos, eliminación directa y seguimiento hasta definir un campeón. |
| 🤝 **Intercolegiados** | Espacio para organizar las competencias en las que la ETITC participa frente a otros colegios. |

## Los deportes

Cada disciplina tiene sus propias reglas. Por eso, el sistema contempla diferentes formas de calcular los puntos y actualizar las clasificaciones.

| Deporte | Sistema de puntuación |
|---|---|
| ⚽ Microfútbol | 3 puntos por victoria, 1 por empate y 0 por derrota. |
| 🏀 Baloncesto | 2 puntos por victoria. No contempla empates. |
| 🏐 Voleibol | Puntuación según los sets ganados y perdidos. |
| 🤾 Balonmano | 3 puntos por victoria, 1 por empate y 0 por derrota. |

El catálogo también contempla fútbol, fútbol sala, tenis de mesa y ajedrez. Además, desde el formulario se puede dar de alta otro deporte.

### Una regla especial: voleibol

En voleibol no basta con saber quién ganó. También importa cómo terminó el encuentro.

| Resultado | Puntos del ganador | Puntos del perdedor |
|---|---:|---:|
| 3-0 o 3-1 | 3 | 0 |
| 3-2 | 2 | 1 |

Un resultado como 2-2 no es válido y el sistema lo rechaza antes de guardarlo. Las reglas de puntuación se aplican según la disciplina correspondiente.

---

## ¿Qué puedes hacer en la plataforma?

### Si vienes a consultar

No necesitas crear una cuenta para revisar la información deportiva disponible.

- Consultar tablas de posiciones por grupo.
- Identificar el curso al que pertenece cada equipo.
- Revisar el calendario completo, jornada por jornada.
- Consultar enfrentamientos y resultados.
- Seguir los cuadros de eliminación directa.
- Identificar las finales y los equipos que avanzan mediante *byes*.

### Si estás organizando una competencia

La plataforma contempla herramientas para gestionar el torneo sin tener que llevar cada cambio manualmente en diferentes archivos.

- Crear competencias y configurar sus fases.
- Definir reglas, fechas y horarios de juego.
- Inscribir y administrar equipos.
- Sortear y reorganizar calendarios.
- Registrar y corregir resultados.
- Propagar los resultados al cuadro de eliminación.
- Reubicar equipos dentro del cuadro.
- Eliminar resultados o cuadros completos.
- Asignar permisos de registrador por correo.

### Roles y permisos

Cada perfil tiene un alcance diferente dentro de la plataforma.

| Rol | Alcance | Permisos |
|---|---|---|
| 👀 **Visitante** | Información pública | Consultar competencias, partidos y clasificaciones. |
| ✍️ **Registrador** | Sus competiciones | Inscribir equipos, gestionar su competencia y registrar resultados. |
| 🛠️ **Administrador** | Toda la plataforma | Administrar competencias, sorteos, cuadros y permisos. |

Los permisos no dependen únicamente de ocultar botones en la interfaz. Se comprueban desde la capa de servicio y cuentan con una segunda línea de protección mediante las políticas RLS de PostgreSQL.

---

## Cómo funciona por dentro

ITC Deportes está organizado siguiendo los principios de **Clean Architecture**. La intención es mantener las reglas del negocio separadas de Streamlit, Supabase y otros servicios externos.

La estructura actual del proyecto es:

```text
itc-deporte/
│
├── app.py
│
├── src/
│   └── itc_deporte/
│       │
│       ├── domain/
│       │   ├── reglas/
│       │   └── motor/
│       │
│       ├── aplicacion/
│       │
│       ├── infraestructura/
│       │
│       └── ui/
│
├── tests/
├── docs/
├── .streamlit/
└── requirements.txt
```

### Las capas

| Capa | Responsabilidad |
|---|---|
| `domain/` | Reglas deportivas, puntuación, desempates, clasificación y generación de cuadros. |
| `aplicacion/` | Casos de uso, coordinación de operaciones, permisos y puertos. |
| `infraestructura/` | Conexiones con Supabase y repositorios en memoria. |
| `ui/` | Vistas, componentes y presentación de la aplicación. |
| `tests/` | Pruebas automatizadas. |
| `docs/` | Documentación técnica y decisiones del proyecto. |

### Decisiones técnicas

Hay varias decisiones detrás del funcionamiento de ITC Deportes que vale la pena destacar:

**1. Reglas deportivas intercambiables**

Cada deporte puede tener su propio sistema de puntuación y formato de competencia. Esto permite incorporar nuevas reglas sin tener que modificar las existentes.

**2. Cuadros de eliminación inmutables**

Al registrar un resultado, el motor devuelve un nuevo cuadro con los avances correspondientes. De esta manera, la propagación se calcula antes de guardar el resultado completo.

**3. Cuadros sin límite fijo de 16 equipos**

La estructura puede crecer según la cantidad de participantes y completar los espacios necesarios mediante *byes*.

**4. Sorteos reproducibles**

El generador recibe una semilla para controlar el azar. Con la misma entrada y semilla se puede reproducir el mismo sorteo, lo que facilita las pruebas.

**5. Pruebas sin depender de la red**

La suite principal utiliza repositorios en memoria. También existen pruebas de contrato que pueden ejecutarse contra Supabase real.

**6. Disponibilidad de la aplicación**

Un workflow programado visita la aplicación periódicamente para ayudar a mantenerla activa en Streamlit Cloud.

---

## Tecnologías utilizadas

| Tecnología | Función dentro del proyecto |
|---|---|
| Python 3.11+ | Lenguaje principal de desarrollo. |
| Streamlit | Interfaz web de la aplicación. |
| Supabase | Servicios de backend. |
| PostgreSQL | Base de datos relacional. |
| Supabase Auth | Autenticación de usuarios. |
| Row Level Security | Control de acceso a los datos. |
| Pytest | Pruebas automatizadas. |
| Git | Control de versiones. |
| GitHub Actions | Automatización de tareas y CI. |

---

## Bitácora de errores memorables

No todo en el desarrollo sale a la primera. Algunos errores terminaron convirtiéndose en pruebas que ayudan a evitar que vuelvan a aparecer.

Estos son algunos de los casos que dejaron aprendizajes importantes:

- 🕳️ **La primera competición no se podía crear.** El servicio existía y sus pruebas pasaban, pero ningún botón lo invocaba. Esto dejó la necesidad de comprobar que los servicios tengan una ruta real desde la interfaz.

- 🪪 **Todos entraban como visitantes.** Se estaba guardando el identificador del usuario en lugar del token. Supabase no reconocía correctamente la sesión y el repositorio en memoria era menos estricto que el real. Se ajustó el doble de pruebas para reproducir ese comportamiento.

- 👻 **Un usuario llamado `anonimo` tumbó producción.** PostgreSQL esperaba un UUID y recibió una cadena de texto. El problema aparecía especialmente cuando la base de datos estaba vacía.

- 📉 **Una conexión muerta del pool dañaba la página.** Un problema de transporte podía interrumpir la experiencia completa. Se incorporó un mecanismo de reintento antes de dar la operación por fallida.

La idea es que los errores importantes no se queden solamente en una corrección: también deben dejar una prueba que ayude a prevenir regresiones.

---

## Ejecutar ITC Deportes localmente

### Requisitos

- Python 3.11 o superior.
- Git.
- Credenciales de un proyecto de Supabase.

### 1. Clonar el repositorio

```bash
git clone https://github.com/JDVB-bit/itc-deporte.git
cd itc-deporte
```

### 2. Crear un entorno virtual

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux o macOS:

```bash
source venv/bin/activate
```

### 4. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 5. Configurar las credenciales

Crea el archivo `.streamlit/secrets.toml` con las credenciales correspondientes al proyecto de Supabase.

```toml
SUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_ANON_KEY = "tu-clave-anon"
SUPABASE_KEY = "tu-clave-service-role"
```

Las claves se encuentran en la configuración de API de Supabase.

> **Importante:** la clave `service_role` tiene privilegios elevados. Nunca debe exponerse al navegador, publicarse en GitHub ni compartirse. Utiliza únicamente las credenciales necesarias para cada entorno.

### 6. Preparar la base de datos

Consulta la documentación de configuración:

[`docs/FASE_7.md`](docs/FASE_7.md)

### 7. Ejecutar la aplicación

```bash
streamlit run app.py
```

---

## Pruebas automatizadas

El proyecto utiliza Pytest para comprobar las reglas deportivas, los casos de uso y el comportamiento de sus componentes.

Ejecutar la suite completa:

```bash
pytest
```

Ejecutar las pruebas contra Supabase:

```bash
pytest -m supabase
```

> ⚠️ **Atención:** las pruebas marcadas con `supabase` vacían las tablas antes y después de cada ejecución. Deben utilizarse exclusivamente en un proyecto de pruebas, nunca en la base de datos de producción.

---

## Documentación técnica

Para conocer más sobre las decisiones y configuraciones del proyecto:

| Documento | Contenido |
|---|---|
| [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md) | Arquitectura y decisiones de refactorización. |
| [`docs/FASE_7.md`](docs/FASE_7.md) | Configuración del esquema de Supabase. |
| [`docs/MIGRACION_AUTH.md`](docs/MIGRACION_AUTH.md) | Migración de autenticación propia a Supabase Auth. |

---

## Lo que viene

La aplicación funciona actualmente con Streamlit, pero la separación de las reglas del negocio permite plantear una evolución hacia una arquitectura independiente de frontend y backend.

La siguiente etapa contempla:

| Tecnología | Objetivo |
|---|---|
| React + Vite + TypeScript | Construir un frontend independiente. |
| Tailwind CSS | Desarrollar el sistema de estilos. |
| FastAPI | Crear una API REST. |
| Pydantic | Validar y estructurar los datos. |
| Supabase | Mantener PostgreSQL y la autenticación. |
| Cloudflare Pages | Alojar el frontend. |
| Render | Desplegar el backend. |

La migración se realizará progresivamente, conservando las funcionalidades existentes y aprovechando la separación por capas que ya tiene el proyecto.

---

## Autor

<div align="center">

**Hecho por [Juan David Vieda Bohórquez](https://github.com/JDVB-bit)**

ITC Deportes es un proyecto de desarrollo de software creado para la comunidad educativa de la ETITC.

Una iniciativa que reúne programación, bases de datos, arquitectura de software y desarrollo web alrededor de una necesidad real del colegio.

**ITC DEPORTES · Todo el intercurso, en un solo lugar.** 🏆

</div>