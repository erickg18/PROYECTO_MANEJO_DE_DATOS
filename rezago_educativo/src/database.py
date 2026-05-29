import pandas as pd
import sqlite3
import os

DB_PATH = "data/rezago_educativo.db"

# ─── Crear y cargar BD ────────────────────────────────────

def crear_base_de_datos(df: pd.DataFrame, db_path: str = DB_PATH):
    """Crea la base de datos SQLite y carga los datos."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        DROP TABLE IF EXISTS estados;
        DROP TABLE IF EXISTS indicadores_2020;
        DROP TABLE IF EXISTS historico_grado;
        DROP TABLE IF EXISTS historico_abandono;

        CREATE TABLE estados (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad TEXT NOT NULL UNIQUE,
            nivel_rezago TEXT
        );

        CREATE TABLE indicadores_2020 (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad        TEXT NOT NULL,
            total_pob      INTEGER,
            pct_analfabeta REAL,
            grado_promedio REAL,
            FOREIGN KEY (entidad) REFERENCES estados(entidad)
        );

        CREATE TABLE historico_grado (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad TEXT NOT NULL,
            anio    INTEGER,
            sexo    TEXT,
            grado   REAL,
            FOREIGN KEY (entidad) REFERENCES estados(entidad)
        );

        CREATE TABLE historico_abandono (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad TEXT NOT NULL,
            anio    INTEGER,
            tasa    REAL,
            FOREIGN KEY (entidad) REFERENCES estados(entidad)
        );
    """)

    # Poblar estados
    for _, fila in df.iterrows():
        cursor.execute(
            "INSERT OR IGNORE INTO estados (entidad, nivel_rezago) VALUES (?,?)",
            (fila['entidad'], fila.get('nivel_rezago', 'N/A'))
        )

    # Poblar indicadores_2020
    for _, fila in df.iterrows():
        cursor.execute(
            "INSERT INTO indicadores_2020 VALUES (NULL,?,?,?,?)",
            (fila['entidad'], int(fila['total']),
             fila['pct_analfabeta'], fila['grado_2020_total'])
        )

    # Poblar historico_grado (long format)
    for _, fila in df.iterrows():
        for anio, col_t, col_h, col_m in [
            (2010, 'grado_2010_total', 'grado_2010_hombres', 'grado_2010_mujeres'),
            (2015, 'grado_2015_total', 'grado_2015_hombres', 'grado_2015_mujeres'),
            (2020, 'grado_2020_total', 'grado_2020_hombres', 'grado_2020_mujeres'),
        ]:
            cursor.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                           (fila['entidad'], anio, 'Total',   fila[col_t]))
            cursor.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                           (fila['entidad'], anio, 'Hombres', fila[col_h]))
            cursor.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                           (fila['entidad'], anio, 'Mujeres', fila[col_m]))

    # Poblar historico_abandono
    for _, fila in df.iterrows():
        for anio, col in [(2000,'abandono_sec_2000'),(2010,'abandono_sec_2010'),
                          (2020,'abandono_sec_2020'),(2023,'abandono_sec_2023')]:
            cursor.execute("INSERT INTO historico_abandono VALUES (NULL,?,?,?)",
                           (fila['entidad'], anio, fila[col]))

    conn.commit()
    conn.close()
    print(f"✓ Base de datos creada en: {db_path}")


# ─── Consultas ────────────────────────────────────────────

def ejecutar_query(query: str, db_path: str = DB_PATH) -> pd.DataFrame:
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def consultas_demo(db_path: str = DB_PATH):

    print("\n📋 CONSULTA 1 — Estados por nivel de rezago:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT nivel_rezago, COUNT(*) as num_estados
        FROM estados
        GROUP BY nivel_rezago
        ORDER BY num_estados DESC
    """)
    print(df.to_string(index=False))

    print("\n📋 CONSULTA 2 — Top 5 estados con mayor analfabetismo:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT e.entidad, e.nivel_rezago,
               i.pct_analfabeta, i.grado_promedio
        FROM estados e
        JOIN indicadores_2020 i ON e.entidad = i.entidad
        ORDER BY i.pct_analfabeta DESC
        LIMIT 5
    """)
    print(df.to_string(index=False))

    print("\n📋 CONSULTA 3 — Evolución del grado promedio nacional (Total):")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT anio, ROUND(AVG(grado), 2) as grado_promedio_nacional
        FROM historico_grado
        WHERE sexo = 'Total'
        GROUP BY anio
        ORDER BY anio
    """)
    print(df.to_string(index=False))

    print("\n📋 CONSULTA 4 — Brecha de género por estado en 2020:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT h.entidad,
               MAX(CASE WHEN sexo='Hombres' THEN grado END) as hombres,
               MAX(CASE WHEN sexo='Mujeres' THEN grado END) as mujeres,
               ROUND(MAX(CASE WHEN sexo='Hombres' THEN grado END) -
                     MAX(CASE WHEN sexo='Mujeres' THEN grado END), 2) as brecha
        FROM historico_grado h
        WHERE anio = 2020
        GROUP BY h.entidad
        ORDER BY brecha DESC
        LIMIT 8
    """)
    print(df.to_string(index=False))

    print("\n📋 CONSULTA 5 — Estados con mejora en abandono escolar 2000→2023:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT e.entidad, e.nivel_rezago,
               a2000.tasa as abandono_2000,
               a2023.tasa as abandono_2023,
               ROUND(a2000.tasa - a2023.tasa, 2) as mejora
        FROM estados e
        JOIN historico_abandono a2000 ON e.entidad=a2000.entidad AND a2000.anio=2000
        JOIN historico_abandono a2023 ON e.entidad=a2023.entidad AND a2023.anio=2023
        ORDER BY mejora DESC
        LIMIT 8
    """)
    print(df.to_string(index=False))


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")
    crear_base_de_datos(df)
    consultas_demo()