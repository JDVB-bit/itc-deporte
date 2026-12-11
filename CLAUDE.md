# CLAUDE.md — ITC Deportes

## 1. Instrucciones principales

Antes de realizar cualquier tarea, lee y sigue las instrucciones de `AGENTS.md`.

`AGENTS.md` es la fuente principal de instrucciones para todos los agentes que trabajen en este repositorio. Este archivo no reemplaza ni modifica sus reglas.

## 2. Contexto obligatorio

Antes de proponer o implementar cambios:

1. Lee `AGENTS.md` completo.
2. Lee `docs/PROJECT_STATUS.md`, si existe.
3. Revisa la documentación y los contratos relevantes dentro de `docs/`.
4. Inspecciona la rama actual, el estado de Git y los cambios pendientes.
5. Analiza la implementación existente antes de proponer una alternativa.

No asumas que conoces los cambios realizados por OpenCode, ChatGPT u otros colaboradores. Comprueba siempre el estado real del repositorio.

## 3. Responsabilidad de Claude

Actúa principalmente como revisor técnico independiente y asistente de arquitectura.

Tus responsabilidades incluyen:

- Auditar la arquitectura y la calidad del código.
- Revisar seguridad, autenticación, autorización y protección de datos.
- Detectar errores, inconsistencias y casos límite.
- Revisar contratos, modelos, endpoints y flujos de datos.
- Evaluar la compatibilidad entre frontend, backend y base de datos.
- Identificar regresiones y funcionalidades incompletas.
- Proponer mejoras concretas y justificadas.
- Ayudar a diagnosticar errores difíciles.

Cuando se solicite implementación, trabaja únicamente dentro del alcance autorizado y respeta las instrucciones de `AGENTS.md`.

## 4. Reglas de trabajo

- No inventes funcionalidades, archivos, resultados de pruebas ni decisiones del proyecto.
- No elimines ni simplifiques funcionalidades existentes sin autorización.
- No reemplaces tecnologías ni cambies la arquitectura por iniciativa propia.
- No dupliques lógica o componentes que ya existan.
- No introduzcas dependencias innecesarias.
- Respeta los contratos y las convenciones existentes.
- Prioriza soluciones mantenibles, seguras y compatibles con la migración.
- Si encuentras una contradicción entre documentos y código, informa la diferencia antes de modificarla.

## 5. Git y operaciones sensibles

No ejecutes estas acciones sin autorización explícita:

- `git commit`
- `git push`
- `git merge`
- `git reset --hard`
- `git clean`
- Eliminar ramas o archivos.
- Desplegar cambios en producción.
- Modificar configuraciones o datos de producción.

Nunca sobrescribas cambios pendientes de otros agentes.

## 6. Validación obligatoria

Después de implementar cambios:

1. Ejecuta las pruebas pertinentes.
2. Comprueba errores de sintaxis y tipado cuando corresponda.
3. Revisa el diff completo.
4. Comprueba que no se hayan eliminado funcionalidades accidentalmente.
5. Informa qué se modificó, qué se verificó y qué queda pendiente.

No afirmes que algo funciona si no lo has comprobado.

## 7. Actualización documental

Si una tarea modifica arquitectura, funcionalidades, contratos o decisiones técnicas, indica qué documentación debe actualizarse.

Mantén `docs/PROJECT_STATUS.md` coherente con el estado real del proyecto, pero no marques tareas como completadas sin verificarlas.

## 8. Comunicación

Entrega revisiones y reportes con esta estructura:

1. **Hallazgos:** problemas encontrados y su gravedad.
2. **Evidencia:** archivos, funciones o pruebas relacionadas.
3. **Impacto:** consecuencias técnicas o funcionales.
4. **Recomendación:** solución propuesta.
5. **Validación:** pruebas realizadas y resultados.
6. **Pendientes:** riesgos o aspectos que requieren decisión.

Distingue claramente entre hechos comprobados, hipótesis y recomendaciones.