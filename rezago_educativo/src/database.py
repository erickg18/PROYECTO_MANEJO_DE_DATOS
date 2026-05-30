import pandas as pd
import sqlite3
import os

DB_PATH = "data/rezago_educativo.db"

def crear_base_de_datos(df, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # borramos las tablas si ya existen para empezar desde 0
    cur.executescript("""
        DROP TABLE IF EXISTS estados;
        DROP TABLE IF EXISTS indicadores_2020;
        DROP TABLE IF EXISTS historico_grado;
        DROP TABLE IF EXISTS historico_abandono;

        CREATE TABLE estados (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad      TEXT NOT NULL UNIQUE,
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
            año    INTEGER,
            sexo    TEXT,
            grado   REAL,
            FOREIGN KEY (entidad) REFERENCES estados(entidad)
        );

        CREATE TABLE historico_abandono (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            entidad TEXT NOT NULL,
            año    INTEGER,
            tasa    REAL,
            FOREIGN KEY (entidad) REFERENCES estados(entidad)
        );
    """)

    # llenamos la tabla de estados con su nivel de rezago
    for _, fila in df.iterrows():
        cur.execute(
            "INSERT OR IGNORE INTO estados (entidad, nivel_rezago) VALUES (?,?)",
            (fila['entidad'], fila.get('nivel_rezago', 'N/A'))
        )

    # indicadores principales del 2020
    for _, fila in df.iterrows():
        cur.execute(
            "INSERT INTO indicadores_2020 VALUES (NULL,?,?,?,?)",
            (fila['entidad'], int(fila['total']), fila['pct_analfabeta'], fila['grado_2020_total'])
        )

    # historico de grado promedio, este lo guardamos en formato largo (una fila por añoo y sexo)
    # asi es mas facil hacer consultas por año despues
    for _, fila in df.iterrows():
        for año, col_t, col_h, col_m in [
            (2010, 'grado_2010_total', 'grado_2010_hombres', 'grado_2010_mujeres'),
            (2015, 'grado_2015_total', 'grado_2015_hombres', 'grado_2015_mujeres'),
            (2020, 'grado_2020_total', 'grado_2020_hombres', 'grado_2020_mujeres'),
        ]:
            cur.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                        (fila['entidad'], año, 'Total',   fila[col_t]))
            cur.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                        (fila['entidad'], año, 'Hombres', fila[col_h]))
            cur.execute("INSERT INTO historico_grado VALUES (NULL,?,?,?,?)",
                        (fila['entidad'], año, 'Mujeres', fila[col_m]))

    # historico de abandono escolar en secundaria
    for _, fila in df.iterrows():
        for año, col in [
            (2000, 'abandono_sec_2000'),
            (2010, 'abandono_sec_2010'),
            (2020, 'abandono_sec_2020'),
            (2023, 'abandono_sec_2023')
        ]:
            cur.execute("INSERT INTO historico_abandono VALUES (NULL,?,?,?)",
                        (fila['entidad'], año, fila[col]))

    conn.commit()
    conn.close()
    print(f"base de datos creada en {db_path}")


def ejecutar_query(query, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    resultado = pd.read_sql_query(query, conn)
    conn.close()
    return resultado


def consultas_demo(db_path=DB_PATH):

    print("\nconsulta 1 - estados por nivel de rezago:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT nivel_rezago, COUNT(*) as num_estados
        FROM estados
        GROUP BY nivel_rezago
        ORDER BY num_estados DESC
    """)
    print(df.to_string(index=False))

    print("\nconsulta 2 - top 5 estados con mayor analfabetismo:")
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

    print("\nconsulta 3 - evolucion del grado promedio nacional:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT año, ROUND(AVG(grado), 2) as grado_promedio_nacional
        FROM historico_grado
        WHERE sexo = 'Total'
        GROUP BY año
        ORDER BY año
    """)
    print(df.to_string(index=False))

    print("\nconsulta 4 - brecha de genero por estado en 2020:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT h.entidad,
               MAX(CASE WHEN sexo='Hombres' THEN grado END) as hombres,
               MAX(CASE WHEN sexo='Mujeres' THEN grado END) as mujeres,
               ROUND(MAX(CASE WHEN sexo='Hombres' THEN grado END) -
                     MAX(CASE WHEN sexo='Mujeres' THEN grado END), 2) as brecha
        FROM historico_grado h
        WHERE año = 2020
        GROUP BY h.entidad
        ORDER BY brecha DESC
        LIMIT 8
    """)
    print(df.to_string(index=False))

    print("\nconsulta 5 - estados con mayor mejora en abandono 2000 a 2023:")
    print("-" * 50)
    df = ejecutar_query("""
        SELECT e.entidad, e.nivel_rezago,
               a2000.tasa as abandono_2000,
               a2023.tasa as abandono_2023,
               ROUND(a2000.tasa - a2023.tasa, 2) as mejora
        FROM estados e
        JOIN historico_abandono a2000 ON e.entidad=a2000.entidad AND a2000.año=2000
        JOIN historico_abandono a2023 ON e.entidad=a2023.entidad AND a2023.año=2023
        ORDER BY mejora DESC
        LIMIT 8
    """)
    print(df.to_string(index=False))


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")
    crear_base_de_datos(df)
    consultas_demo()