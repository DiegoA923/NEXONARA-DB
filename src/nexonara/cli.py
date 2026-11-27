"""Interfaz de línea de comandos (REPL) para NEXONARA-DB."""

from __future__ import annotations

import argparse
from typing import Sequence

from nexonara.engine import Engine

HELP_TEXT = """
Comandos disponibles:
  CREATE TABLE nombre (id INTEGER PRIMARY KEY, col2 TEXT, col3 REAL, col4 BOOLEAN);
  DROP TABLE nombre;
  INSERT INTO nombre VALUES (1, 'Texto', 4.5, true);
  SELECT * FROM nombre;
  SELECT col2 FROM nombre WHERE id = 1;
  SELECT * FROM nombre WHERE id BETWEEN 1 AND 10;
  SELECT * FROM nombre WHERE col3 >= 4.0 AND col4 = true ORDER BY id DESC;
  UPDATE nombre SET col3 = 5.0 WHERE id = 1;
  DELETE FROM nombre WHERE id = 1;
  tablas   -> Lista las tablas existentes
  ayuda    -> Muestra esta guía
  salir    -> Guarda y cierra el motor
"""


def _format_table(columns: list[str], rows: list[list[object]]) -> str:
    widths = [len(col) for col in columns]
    str_rows = [[str(val) for val in row] for row in rows]
    for row in str_rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    header = " | ".join(col.ljust(widths[i]) for i, col in enumerate(columns))
    sep = "-+-".join("-" * w for w in widths)
    body = [
        " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row))
        for row in str_rows
    ]
    return "\n".join([header, sep, *body, f"({len(rows)} fila(s))"])


def run_repl(data_dir: str = "data") -> None:
    print("NEXONARA-DB — Motor relacional con índice AVL")
    print("Escribe 'ayuda' para ver ejemplos de comandos, 'tablas' o 'salir'.\n")
    with Engine(data_dir) as db:
        while True:
            try:
                raw = input("nexonara> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSaliendo...")
                break

            if not raw:
                continue
            low = raw.lower()
            if low in {"salir", "exit", "quit"}:
                print("Datos guardados. Hasta luego.")
                break
            if low in {"ayuda", "help"}:
                print(HELP_TEXT.strip())
                continue
            if low in {"tablas", "tables"}:
                tables = db.catalog.list_tables()
                print("Tablas:", ", ".join(tables) if tables else "(ninguna)")
                continue

            try:
                result = db.execute(raw)
                if result.columns:
                    print(_format_table(result.columns, result.rows))
                elif result.message:
                    print(result.message)
            except Exception as exc:
                print(f"[ERROR] {exc}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="NEXONARA-DB REPL")
    parser.add_argument("--data-dir", default="data", help="Directorio de datos persistidos")
    args = parser.parse_args(argv)
    run_repl(args.data_dir)


if __name__ == "__main__":
    main()