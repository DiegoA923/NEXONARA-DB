"""Interfaz gráfica minimalista para NEXONARA-DB con visualización del árbol AVL."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

from nexonara.engine import Engine
from nexonara.index.avl import AVLNode
from nexonara.seed import load_dataset

SQL_TEMPLATES: dict[str, str] = {
    "CREATE TABLE (Ejemplo)": "CREATE TABLE demo (id INTEGER PRIMARY KEY, nombre TEXT, nota REAL, activo BOOLEAN);",
    "INSERT INTO (Ejemplo)": "INSERT INTO demo VALUES (1, 'Ejemplo', 4.5, true);",
    "SELECT Todo": "SELECT * FROM demo;",
    "SELECT por Clave (AVL)": "SELECT * FROM demo WHERE id = 1;",
    "SELECT por Rango (BETWEEN)": "SELECT * FROM demo WHERE id BETWEEN 1 AND 5;",
    "UPDATE (Ejemplo)": "UPDATE demo SET nota = 5.0 WHERE id = 1;",
    "DELETE (Ejemplo)": "DELETE FROM demo WHERE id = 1;",
    "DROP TABLE (Ejemplo)": "DROP TABLE demo;",
}


class NexonaraGUI:
    def __init__(self, root: tk.Tk, data_dir: str = "data") -> None:
        self.root = root
        self.root.title("NEXONARA-DB — Motor Relacional & Visualizador AVL")
        self.root.geometry("1140x690")
        self.root.minsize(920, 560)

        self.db = Engine(data_dir)
        self.selected_table = tk.StringVar()
        self.selected_template = tk.StringVar(value="Plantillas SQL...")

        self._build_ui()
        self._refresh_tables()

    def _build_ui(self) -> None:
        # Barra superior: selector de tabla y acciones rápidas
        top_bar = ttk.Frame(self.root, padding=8)
        top_bar.pack(fill=tk.X)

        ttk.Label(top_bar, text="Tabla activa:").pack(side=tk.LEFT, padx=(0, 6))
        self.table_combo = ttk.Combobox(
            top_bar, textvariable=self.selected_table, state="readonly", width=22
        )
        self.table_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.table_combo.bind("<<ComboboxSelected>>", lambda _e: self._on_table_change())

        ttk.Button(top_bar, text="Ver todo (SELECT *)", command=self._select_all).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top_bar, text="Cargar dataset small", command=self._load_small).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(top_bar, text="Refrescar AVL", command=self._draw_avl).pack(
            side=tk.LEFT, padx=4
        )

        # Panel de consulta SQL con menú desplegable de plantillas
        query_frame = ttk.LabelFrame(self.root, text="Consola SQL", padding=8)
        query_frame.pack(fill=tk.X, padx=8, pady=(0, 6))

        self.template_combo = ttk.Combobox(
            query_frame,
            textvariable=self.selected_template,
            values=list(SQL_TEMPLATES.keys()),
            state="readonly",
            width=25,
        )
        self.template_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.template_combo.bind("<<ComboboxSelected>>", self._on_template_select)

        self.sql_entry = tk.Entry(query_frame, font=("Consolas", 11))
        self.sql_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.sql_entry.insert(0, SQL_TEMPLATES["CREATE TABLE (Ejemplo)"])
        self.sql_entry.bind("<Return>", lambda _e: self._run_sql())

        ttk.Button(query_frame, text="Ejecutar SQL", command=self._run_sql).pack(side=tk.RIGHT)

        # Barra de estado
        self.status_var = tk.StringVar(value="Motor listo.")
        status_lbl = ttk.Label(
            self.root, textvariable=self.status_var, foreground="#1f6feb", padding=(10, 2)
        )
        status_lbl.pack(fill=tk.X)

        # Panel dividido: Resultados (izquierda) y Árbol AVL (derecha)
        paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # Izquierda: Tabla de resultados
        left_frame = ttk.LabelFrame(paned, text="Registros / Resultado", padding=6)
        paned.add(left_frame, weight=1)

        self.tree_table = ttk.Treeview(left_frame, show="headings")
        scroll_y = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=self.tree_table.yview)
        self.tree_table.configure(yscrollcommand=scroll_y.set)
        self.tree_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Derecha: Lienzo del Árbol AVL
        right_frame = ttk.LabelFrame(
            paned, text="Índice AVL en Memoria (Clave | Altura)", padding=6
        )
        paned.add(right_frame, weight=1)

        self.avl_info_var = tk.StringVar(value="Sin índice activo")
        ttk.Label(right_frame, textvariable=self.avl_info_var).pack(anchor=tk.W, pady=(0, 4))

        self.canvas = tk.Canvas(right_frame, bg="#0d1117", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda _e: self._draw_avl())

    def _on_template_select(self, _event: Any = None) -> None:
        choice = self.selected_template.get()
        sql = SQL_TEMPLATES.get(choice)
        if sql:
            self.sql_entry.delete(0, tk.END)
            self.sql_entry.insert(0, sql)
            self.sql_entry.focus_set()

    def _refresh_tables(self) -> None:
        tables = sorted(self.db.catalog.list_tables())
        self.table_combo["values"] = tables
        if tables:
            if self.selected_table.get() not in tables:
                self.selected_table.set(tables[0])
        else:
            self.selected_table.set("")
        self._draw_avl()

    def _on_table_change(self) -> None:
        self._select_all()
        self._draw_avl()

    def _load_small(self) -> None:
        try:
            if "estudiantes" in self.db.catalog.list_tables():
                self.db.execute("DROP TABLE estudiantes;")
            self.db.close()
            total = load_dataset("small", self.db.data_dir)
            self.db = Engine(self.db.data_dir)
            self.selected_table.set("estudiantes")
            self._refresh_tables()
            self._select_all()
            self.status_var.set(f"Dataset 'small' cargado ({total} sentencias).")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _select_all(self) -> None:
        table = self.selected_table.get()
        if not table:
            return
        try:
            res = self.db.execute(f"SELECT * FROM {table};")
            self._render_table(res.columns, res.rows)
            self.status_var.set(f"{len(res.rows)} fila(s) en '{table}'.")
        except Exception as exc:
            self.status_var.set(f"Error: {exc}")

    def _run_sql(self) -> None:
        sql = self.sql_entry.get().strip()
        if not sql:
            return
        try:
            res = self.db.execute(sql)
            self._refresh_tables()
            if res.columns:
                self._render_table(res.columns, res.rows)
                self.status_var.set(f"OK — {len(res.rows)} fila(s) devuelta(s).")
            else:
                self.status_var.set(res.message or "Sentencia ejecutada.")
                self._select_all()
        except Exception as exc:
            self.status_var.set(f"Error SQL: {exc}")
            messagebox.showerror("Error de ejecución", str(exc))

    def _render_table(self, columns: list[str], rows: list[list[Any]]) -> None:
        self.tree_table.delete(*self.tree_table.get_children())
        self.tree_table["columns"] = columns
        for col in columns:
            self.tree_table.heading(col, text=col)
            self.tree_table.column(col, width=max(90, len(col) * 12), anchor=tk.CENTER)
        for row in rows:
            self.tree_table.insert("", tk.END, values=row)

    def _draw_avl(self) -> None:
        self.canvas.delete("all")
        table = self.selected_table.get()
        if not table or table not in self.db.catalog.list_tables():
            self.avl_info_var.set("Crea o selecciona una tabla para ver su árbol AVL.")
            return

        rt = self.db.executor._runtime(table)
        tree = rt.index
        n = len(tree)
        h = tree.root.height if tree.root else 0
        bal = tree.is_balanced()
        self.avl_info_var.set(
            f"Tabla: {table} | Nodos: {n} | Altura AVL: {h} | Balanceado: {bal}"
        )

        if not tree.root:
            self.canvas.create_text(
                self.canvas.winfo_width() // 2 or 240,
                120,
                text="(Árbol AVL vacío)",
                fill="#8b949e",
                font=("Segoe UI", 11),
            )
            return

        if n > 63:
            self.canvas.create_text(
                self.canvas.winfo_width() // 2 or 240,
                120,
                text=f"Árbol con {n} nodos (altura {h}).\nVisualización gráfica optimizada hasta 63 nodos.",
                fill="#8b949e",
                font=("Segoe UI", 11),
                justify=tk.CENTER,
            )
            return

        width = max(self.canvas.winfo_width(), 460)
        self._draw_node(tree.root, width / 2, 42, width / 4)

    def _draw_node(self, node: AVLNode | None, x: float, y: float, dx: float) -> None:
        if node is None:
            return
        dy = 68
        if node.left is not None:
            self.canvas.create_line(x, y, x - dx, y + dy, fill="#30363d", width=2)
            self._draw_node(node.left, x - dx, y + dy, max(dx / 2, 22))
        if node.right is not None:
            self.canvas.create_line(x, y, x + dx, y + dy, fill="#30363d", width=2)
            self._draw_node(node.right, x + dx, y + dy, max(dx / 2, 22))

        r = 21
        self.canvas.create_oval(
            x - r, y - r, x + r, y + r, fill="#1f6feb", outline="#58a6ff", width=2
        )
        self.canvas.create_text(
            x, y - 4, text=str(node.key), fill="#ffffff", font=("Consolas", 10, "bold")
        )
        self.canvas.create_text(
            x, y + 10, text=f"h={node.height}", fill="#c9d1d9", font=("Consolas", 7)
        )

    def on_close(self) -> None:
        self.db.close()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    app = NexonaraGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()