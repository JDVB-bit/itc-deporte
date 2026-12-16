#!/usr/bin/env python3
"""Genera docs/PASO_2.sql concatenando esquema.sql y permisos.sql.

Este script trata PASO_2.sql como artefacto generado. No se edita a mano:
se regenera desde las fuentes cada vez que cambian.
"""

from pathlib import Path


def main() -> None:
    raiz = Path(__file__).resolve().parent.parent
    esquema = raiz / "src" / "itc_deporte" / "infraestructura" / "supabase" / "esquema.sql"
    permisos = raiz / "src" / "itc_deporte" / "infraestructura" / "supabase" / "permisos.sql"
    salida = raiz / "docs" / "PASO_2.sql"

    contenido_esquema = esquema.read_text(encoding="utf-8")
    contenido_permisos = permisos.read_text(encoding="utf-8")

    # Separador visual entre los dos archivos
    separador = "\n" + "-" * 80 + "\n\n"

    salida.write_text(
        contenido_esquema + separador + contenido_permisos,
        encoding="utf-8",
    )
    print(f"Generado {salida.relative_to(raiz)}")


if __name__ == "__main__":
    main()