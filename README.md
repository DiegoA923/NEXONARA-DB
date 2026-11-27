# NEXONARA-DB

Proyecto final de Ciencias de la Computación I: motor de base de datos relacional implementado en Python desde cero, con almacenamiento paginado en disco e indexación mediante árbol autobalanceado **AVL**.

## Requisitos

- Python 3.11 o superior
- Git

## Instalación desde cero

```powershell
git clone https://github.com/DiegoA923/NEXONARA-DB.git
cd NEXONARA-DB
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` instala el proyecto en modo editable junto con `pytest`.

## Uso

### 1. Consola interactiva (REPL)

```powershell
python -m nexonara
```

Dentro de `nexonara>` puedes escribir `ayuda`, `tablas`, sentencias SQL terminadas en `;` o `salir`.

### 2. Interfaz gráfica con visualizador de Árbol AVL (Extra crédito)

```powershell
python -m nexonara.gui
```

### 3. Cargar datasets de prueba (pequeño y mediano)

```powershell
python -m nexonara.seed --dataset small
python -m nexonara.seed --dataset medium
```

## Pruebas automatizadas

```powershell
python -m pytest
```

## Sintaxis SQL soportada (Ejemplos)

```sql
-- Gestión de esquemas
CREATE TABLE estudiantes (id INTEGER PRIMARY KEY, nombre TEXT, promedio REAL, activo BOOLEAN);
DROP TABLE estudiantes;

-- Inserción
INSERT INTO estudiantes VALUES (1, 'Ana', 4.5, true);

-- Consultas (por clave primaria, rango en índice AVL, igualdad/filtros y recorrido ordenado)
SELECT * FROM estudiantes;
SELECT * FROM estudiantes WHERE id = 1;
SELECT * FROM estudiantes WHERE id BETWEEN 1 AND 10;
SELECT * FROM estudiantes WHERE promedio >= 4.0 AND activo = true;
SELECT * FROM estudiantes ORDER BY id DESC;

-- Actualización y eliminación
UPDATE estudiantes SET promedio = 4.8, activo = false WHERE id = 1;
DELETE FROM estudiantes WHERE id = 1;
```

## Estructura

```text
src/nexonara/
  catalog/      Metadatos de tablas, columnas y esquemas (catalog.json atómico)
  execution/    Planificador y ejecutor de consultas con atomicidad
  index/        Índice en árbol autobalanceado AVL (sin librerías externas)
  sql/          Lexer, parser y AST SQL propio
  storage/      Páginas de 4096 B con slots, DiskManager y BufferPool LRU
  types/        Tipos de datos (INTEGER, REAL, TEXT, BOOLEAN, NULL) y serialización
  cli.py        Consola interactiva (REPL)
  gui.py        Interfaz gráfica minimalista con dibujo en vivo del Árbol AVL
  seed.py       Cargador de datasets de prueba (small y medium)
tests/          Suite de 22 pruebas automatizadas (CRUD, AVL, persistencia y recuperación)
docs/           Documentación técnica de alcance y arquitectura
datasets/       Datasets de prueba (pequeño y mediano)
data/           Archivos persistidos de la base de datos (ignorados por Git)
```