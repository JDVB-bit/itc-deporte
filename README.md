# ITC Deportes

<p align="center">
  <strong>TODO EL INTERCURSOS, EN UN SOLO LUGAR.</strong>
</p>

<p align="center">
  Plataforma digital para consultar y gestionar las competencias deportivas de la Escuela Tecnológica Instituto Técnico Central (ETITC).
</p>

<p align="center">
  <a href="https://itc-deportes.streamlit.app/">
    <img src="https://img.shields.io/badge/Ver%20aplicaci%C3%B3n-ITC%20Deportes-1f6feb?style=for-the-badge&logo=streamlit&logoColor=white" alt="Ver aplicación">
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/github/last-commit/JDVB-bit/itc-deporte?style=flat-square&label=%C3%9Altimo%20commit" alt="Último commit">
  <img src="https://img.shields.io/github/issues/JDVB-bit/itc-deporte?style=flat-square&label=Issues" alt="Issues">
  <img src="https://img.shields.io/github/stars/JDVB-bit/itc-deporte?style=flat-square&label=Stars" alt="Stars">
  <img src="https://img.shields.io/github/repo-size/JDVB-bit/itc-deporte?style=flat-square&label=Tama%C3%B1o" alt="Tamaño del repositorio">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Supabase-3FCF8E?style=flat-square&logo=supabase&logoColor=white" alt="Supabase">
  <img src="https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Pytest-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="Pytest">
</p>

---

## Sobre el proyecto

**ITC Deportes** es una plataforma web desarrollada para mejorar la organización y el seguimiento de las competencias deportivas de la Escuela Tecnológica Instituto Técnico Central (ETITC).

El proyecto surge de la necesidad de reunir en un mismo lugar la información de los intercursos, evitando que los calendarios, resultados, posiciones y enfrentamientos estén dispersos.

La plataforma busca que estudiantes y encargados de los torneos puedan consultar y gestionar la información deportiva de una manera más sencilla y organizada.

## Objetivos

- Centralizar la información de las competencias deportivas.
- Facilitar la consulta de calendarios, resultados y posiciones.
- Mejorar la organización de los torneos.
- Automatizar la actualización de las tablas de posiciones.
- Facilitar la administración de equipos, partidos y competencias.
- Presentar la información de forma clara y accesible.

## Deportes

| Deporte | Seguimiento |
|---|---|
| ⚽ Microfútbol | Partidos, resultados y clasificaciones. |
| 🏀 Baloncesto | Encuentros y posiciones. |
| 🏐 Voleibol | Competencias y resultados. |
| 🤾 Balonmano | Partidos y seguimiento de torneos. |

## Funcionalidades

### Gestión de competencias

- Creación y administración de competencias.
- Organización de fases y grupos.
- Inscripción y eliminación de equipos.
- Sorteo y distribución de grupos.

### Calendario deportivo

- Organización de encuentros.
- Consulta de jornadas y enfrentamientos.
- Filtros por equipo, estado y jornada.
- Seguimiento de partidos pendientes y finalizados.

### Resultados y estadísticas

- Registro y actualización de resultados.
- Consulta de partidos disputados.
- Tablas de posiciones.
- Clasificaciones por grupos.
- Cuadros de eliminación directa.

### Usuarios y permisos

La plataforma contempla diferentes niveles de acceso:

| Rol | Responsabilidad |
|---|---|
| Administrador | Gestiona la plataforma y sus competencias. |
| Registrador | Realiza las operaciones de gestión autorizadas. |
| Visitante | Consulta la información deportiva disponible. |

## Tecnologías utilizadas

### Aplicación

- **Python:** lenguaje principal del proyecto.
- **Streamlit:** desarrollo de la interfaz web.

### Base de datos y autenticación

- **Supabase:** servicios de backend.
- **PostgreSQL:** gestión de la base de datos relacional.
- **Supabase Auth:** autenticación y gestión de usuarios.
- **Row Level Security (RLS):** políticas para controlar el acceso a los datos.

### Desarrollo y pruebas

- **Pytest:** ejecución de pruebas automatizadas.
- **Git:** control de versiones.
- **GitHub:** alojamiento y gestión del código fuente.

## Arquitectura del proyecto

El proyecto está organizado por capas para separar las reglas del negocio, los casos de uso, los servicios externos y la interfaz.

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
├── docs/
├── .streamlit/
└── requirements.txt
```

**Responsabilidad de cada directorio:**

| Directorio | Responsabilidad |
|---|---|
| `domain/` | Reglas y conceptos principales del negocio. |
| `aplicacion/` | Casos de uso y operaciones de la plataforma. |
| `infraestructura/` | Conexiones externas y persistencia de datos. |
| `ui/` | Vistas y componentes de la interfaz. |
| `tests/` | Pruebas automatizadas. |
| `docs/` | Documentación del proyecto. |

## Instalación y ejecución local

Si deseas ejecutar el proyecto en tu equipo, sigue estos pasos.

### 1. Clonar el repositorio

```bash
git clone https://github.com/JDVB-bit/itc-deporte.git
```

### 2. Entrar al directorio

```bash
cd itc-deporte
```

### 3. Crear un entorno virtual

```bash
python -m venv venv
```

### 4. Activar el entorno virtual

En Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Instalar las dependencias

```bash
pip install -r requirements.txt
```

### 6. Configurar las credenciales

Configura las variables y secretos de Supabase que necesita la aplicación.

No publiques claves privadas, contraseñas ni credenciales en el repositorio.

### 7. Ejecutar la aplicación

```bash
streamlit run app.py
```

## Pruebas

El proyecto utiliza **Pytest** para comprobar el funcionamiento de sus componentes.

Para ejecutar las pruebas:

```bash
pytest
```

## Próximas etapas

El proyecto contempla una evolución progresiva hacia una arquitectura con frontend y backend independientes.

Entre las tecnologías previstas para esta etapa se encuentran:

| Tecnología | Uso previsto |
|---|---|
| React + Vite + TypeScript | Desarrollo del frontend. |
| Tailwind CSS | Estilos y diseño de la interfaz. |
| FastAPI | Desarrollo de la API REST. |
| Pydantic | Validación y estructuración de datos. |
| Supabase | Base de datos y autenticación. |
| Cloudflare Pages | Despliegue del frontend. |
| Render | Despliegue del backend. |

La intención es conservar las funcionalidades actuales y mejorar progresivamente la estructura del proyecto y la experiencia de uso.

## Autor

**Creado y desarrollado por Juan David Vieda Bohórquez.**

ITC Deportes es un proyecto de desarrollo de software orientado a resolver una necesidad real dentro del entorno educativo, aplicando conocimientos de programación, bases de datos, arquitectura de software y desarrollo web.

## Enlaces

- **Aplicación:** https://itc-deportes.streamlit.app/
- **Repositorio:** https://github.com/JDVB-bit/itc-deporte

---

<p align="center">
  <strong>ITC DEPORTES</strong>
  <br>
  Todo el intercurso, en un solo lugar.
  <br><br>
  Desarrollado para la comunidad educativa de la ETITC.
</p>
