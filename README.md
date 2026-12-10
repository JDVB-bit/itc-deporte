# ITC Deportes

<p align="center">
  <strong>TODO EL INTERCURSOS, EN UN SOLO LUGAR.</strong>
</p>

<p align="center">
  Plataforma digital para la gestión y seguimiento de las competencias deportivas escolares de la Escuela Tecnológica Instituto Técnico Central (ETITC).
</p>

<p align="center">
  <a href="https://itc-deportes.streamlit.app/">Ver aplicación</a>
</p>

---

## Sobre el proyecto

**ITC Deportes** es una plataforma web desarrollada para mejorar la organización, administración y seguimiento de los eventos deportivos de la Escuela Tecnológica Instituto Técnico Central (ETITC).

El proyecto nace de la necesidad de centralizar la información de los intercursos en un solo lugar, facilitando el acceso a calendarios, resultados, posiciones y enfrentamientos de las diferentes competencias deportivas.

La plataforma busca ofrecer una experiencia más organizada, accesible y sencilla tanto para los estudiantes como para las personas encargadas de gestionar los torneos.

## Objetivos

- Centralizar la información de las competencias deportivas escolares.
- Facilitar la consulta de calendarios y resultados.
- Mejorar la organización de los torneos.
- Automatizar la actualización de tablas de posiciones.
- Facilitar la administración de equipos, partidos y competencias.
- Ofrecer información deportiva de manera clara y accesible.

## Deportes disponibles

La plataforma contempla las siguientes disciplinas:

| Deporte | Descripción |
|---|---|
| ⚽ Microfútbol | Gestión de partidos, resultados y clasificaciones. |
| 🏀 Baloncesto | Organización de encuentros y posiciones. |
| 🏐 Voleibol | Seguimiento de competencias y resultados. |
| 🤾 Balonmano | Administración y seguimiento de partidos. |

## Funcionalidades principales

### Gestión de competencias
- Creación y administración de competencias.
- Organización de fases y grupos.
- Inscripción y eliminación de equipos.
- Sorteo y distribución de grupos.

### Calendario deportivo
- Organización de los encuentros.
- Consulta de jornadas y enfrentamientos.
- Filtros por equipo, estado y jornada.
- Seguimiento de partidos pendientes y finalizados.

### Resultados y estadísticas
- Registro y actualización de resultados.
- Consulta de partidos disputados.
- Tablas de posiciones.
- Clasificaciones por grupos.
- Cuadros de eliminación directa.

### Administración y usuarios
La plataforma contempla diferentes niveles de acceso:

| Rol | Función |
|---|---|
| Administrador | Gestiona la plataforma y sus competencias. |
| Registrador | Realiza las operaciones de gestión autorizadas. |
| Visitante | Consulta la información deportiva disponible. |

## Tecnologías utilizadas

El proyecto utiliza tecnologías de desarrollo web, bases de datos y herramientas de programación para construir una aplicación organizada y escalable.

### Backend y lógica de aplicación

- **Python:** lenguaje principal utilizado para desarrollar la lógica de la plataforma.
- **Streamlit:** framework utilizado para construir la interfaz web y facilitar la interacción con el sistema.

### Base de datos y autenticación

- **Supabase:** plataforma utilizada para gestionar los servicios de backend.
- **PostgreSQL:** sistema de gestión de bases de datos relacional.
- **Supabase Auth:** autenticación y gestión de usuarios.
- **Row Level Security (RLS):** políticas de seguridad para controlar el acceso a los datos.

### Pruebas y calidad

- **Pytest:** ejecución de pruebas automatizadas.
- **Git:** control de versiones.
- **GitHub:** alojamiento y gestión del código fuente.

## Arquitectura del proyecto

ITC Deportes está organizado mediante una separación por capas, buscando mantener la lógica del negocio independiente de la interfaz y de los servicios externos.

Estructura general:

```text
itc-deporte/
│
├── app.py
│
├── src/
│   └── itc_deporte/
│       ├── domain/
│       ├── aplicacion/
│       ├── infraestructura/
│       └── ui/
│
├── tests/
│
├── docs/
│
├── .streamlit/
│
└── requirements.txt
```

**Responsabilidad de las capas:**

- `domain/`: contiene las reglas y conceptos principales del negocio.
- `aplicacion/`: coordina los casos de uso y las operaciones de la plataforma.
- `infraestructura/`: gestiona la conexión con servicios externos y la persistencia de datos.
- `ui/`: contiene las vistas y componentes de la interfaz.
- `tests/`: reúne las pruebas automatizadas.
- `docs/`: contiene la documentación del proyecto.

## Ejecución local

Para ejecutar el proyecto en un entorno de desarrollo:

**1. Clonar el repositorio**

```bash
git clone URL_DEL_REPOSITORIO
```

**2. Entrar en la carpeta**

```bash
cd itc-deporte
```

**3. Crear un entorno virtual**

```bash
python -m venv venv
```

**4. Activar el entorno virtual en Windows**

```powershell
.\venv\Scripts\Activate.ps1
```

**5. Instalar las dependencias**

```bash
pip install -r requirements.txt
```

**6. Configurar las credenciales**

Configura las variables y secretos de Supabase requeridos por la aplicación. No publiques claves privadas ni credenciales en el repositorio.

**7. Ejecutar la aplicación**

```bash
streamlit run app.py
```

## Pruebas

El proyecto utiliza Pytest para comprobar el funcionamiento de sus componentes y reducir errores durante el desarrollo.

Para ejecutar las pruebas:

```bash
pytest
```

## Próximas etapas

ITC Deportes tiene como objetivo evolucionar hacia una arquitectura más escalable y flexible.

La futura migración contempla:

- **React + Vite + TypeScript:** desarrollo de una interfaz frontend independiente.
- **Tailwind CSS:** construcción y personalización de estilos.
- **FastAPI:** creación de una API REST.
- **Pydantic:** validación y estructuración de datos.
- **Supabase:** continuidad de la base de datos PostgreSQL y autenticación.
- **Cloudflare Pages:** alojamiento del frontend.
- **Render:** despliegue del backend.

Esta migración se realizará progresivamente, buscando conservar las funcionalidades existentes y mejorar la experiencia de los usuarios.

## Autor

**Creado y desarrollado por Juan David Vieda Bohórquez.**

ITC Deportes es un proyecto de desarrollo de software enfocado en aplicar conocimientos de programación, bases de datos, arquitectura de software y desarrollo web para solucionar una necesidad real dentro del entorno educativo.

## Enlaces

- **Aplicación:** https://itc-deportes.streamlit.app/
- **Repositorio:** [GitHub](https://github.com/)

---

<p align="center">
  <strong>ITC DEPORTES</strong><br>
  Todo el intercurso, en un solo lugar.
</p>

<p align="center">
  Desarrollado para la comunidad educativa de la ETITC.
</p>