import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os
import time
import random

DB_PATH = "data/rezago_educativo.db"
OUT = "output/"
os.makedirs(OUT, exist_ok=True)

# colores para cada nivel de rezago, los usamos en todas las graficas
COLORES = {'Alto': '#E74C3C', 'Medio': '#F39C12', 'Bajo': '#27AE60'}
sns.set_theme(style="whitegrid", font_scale=1.1)

def conn():
    return sqlite3.connect(DB_PATH)


def grafica_ranking_grado():
    # ranking horizontal de todos los estados coloreado por nivel de rezago
    df = pd.read_sql("""
        SELECT e.entidad, e.nivel_rezago, i.grado_promedio
        FROM estados e JOIN indicadores_2020 i ON e.entidad = i.entidad
        ORDER BY i.grado_promedio ASC
    """, conn())

    colores = [COLORES[r] for r in df['nivel_rezago']]
    fig, ax = plt.subplots(figsize=(10, 11))
    ax.barh(df['entidad'], df['grado_promedio'], color=colores, edgecolor='white')

    # linea del promedio nacional
    prom = df['grado_promedio'].mean()
    ax.axvline(prom, color='navy', linestyle='--', linewidth=1.5,
               label=f"Promedio nacional: {prom:.2f}")

    ax.set_xlabel("Grado promedio de escolaridad (2020)")
    ax.set_title("Grado Promedio de Escolaridad por Estado — México 2020", fontweight='bold', pad=12)

    parches = [mpatches.Patch(color=v, label=k) for k, v in COLORES.items()]
    ax.legend(handles=parches + [plt.Line2D([0],[0], color='navy', linestyle='--', label='Promedio nacional')],
              loc='lower right')

    plt.tight_layout()
    plt.savefig(f"{OUT}1_ranking_grado.png", dpi=150)
    plt.close()
    print("grafica 1 guardada")


def grafica_dispersion():
    # scatter plot de escolaridad vs analfabetismo
    # se puede ver claramente la correlacion negativa entre ambas variables
    df = pd.read_sql("""
        SELECT e.entidad, e.nivel_rezago,
               i.pct_analfabeta, i.grado_promedio
        FROM estados e JOIN indicadores_2020 i ON e.entidad = i.entidad
    """, conn())

    fig, ax = plt.subplots(figsize=(10, 7))
    for nivel, grupo in df.groupby('nivel_rezago'):
        ax.scatter(grupo['grado_promedio'], grupo['pct_analfabeta'],
                   color=COLORES[nivel], s=100, label=nivel, zorder=3)

    # etiquetamos solo los que tienen mas del 5% de analfabetismo
    for _, fila in df[df['pct_analfabeta'] > 5].iterrows():
        ax.annotate(fila['entidad'].split(' ')[0],
                    (fila['grado_promedio'], fila['pct_analfabeta']),
                    textcoords="offset points", xytext=(6, 3), fontsize=8)

    ax.set_xlabel("Grado promedio de escolaridad 2020")
    ax.set_ylabel("% Analfabetismo")
    ax.set_title("Relacion entre Escolaridad y Analfabetismo por Estado", fontweight='bold')
    ax.legend(title="Nivel de rezago")
    plt.tight_layout()
    plt.savefig(f"{OUT}2_dispersion.png", dpi=150)
    plt.close()
    print("grafica 2 guardada")


def grafica_evolucion():
    # evolucion del grado promedio de 2010 a 2020
    # comparamos 5 estados representativos contra el promedio nacional
    df = pd.read_sql("""
        SELECT entidad, año, grado FROM historico_grado
        WHERE sexo = 'Total'
    """, conn())

    fig, ax = plt.subplots(figsize=(10, 6))

    # promedio nacional primero
    df_nac = df.groupby('año')['grado'].mean().reset_index()
    ax.plot(df_nac['año'], df_nac['grado'], color='navy',
            linewidth=3, linestyle='--', label='Promedio nacional', zorder=5)

    # agregamos el nivel de rezago para usar los colores
    rezago = pd.read_sql("SELECT entidad, nivel_rezago FROM estados", conn())
    df = df.merge(rezago, on='entidad')

    estados_ver = ['Chiapas', 'Oaxaca', 'Guerrero', 'Ciudad de México', 'Nuevo León']
    for estado in estados_ver:
        sub = df[df['entidad'] == estado]
        nivel = sub['nivel_rezago'].iloc[0]
        ax.plot(sub['año'], sub['grado'],
                color=COLORES[nivel], marker='o', linewidth=1.8, label=estado)

    ax.set_xticks([2010, 2015, 2020])
    ax.set_xlabel("Año")
    ax.set_ylabel("Grado promedio de escolaridad")
    ax.set_title("Evolucion del Grado Promedio de Escolaridad 2010-2020", fontweight='bold')
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{OUT}3_evolucion.png", dpi=150)
    plt.close()
    print("grafica 3 guardada")


def grafica_brecha_genero():
    # top 10 estados con mayor diferencia de grado entre hombres y mujeres
    df = pd.read_sql("""
        SELECT h.entidad,
               MAX(CASE WHEN sexo='Hombres' THEN grado END) as hombres,
               MAX(CASE WHEN sexo='Mujeres' THEN grado END) as mujeres
        FROM historico_grado h
        JOIN estados e ON h.entidad = e.entidad
        WHERE h.año = 2020
        GROUP BY h.entidad
        ORDER BY (MAX(CASE WHEN sexo='Hombres' THEN grado END) -
                  MAX(CASE WHEN sexo='Mujeres' THEN grado END)) DESC
        LIMIT 10
    """, conn())

    x = range(len(df))
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar([i - 0.2 for i in x], df['hombres'], width=0.4, color='#2980B9', label='Hombres')
    ax.bar([i + 0.2 for i in x], df['mujeres'], width=0.4, color='#E91E8C', label='Mujeres')

    ax.set_xticks(list(x))
    ax.set_xticklabels([e.split(' ')[0] for e in df['entidad']], rotation=30, ha='right')
    ax.set_ylabel("Grado promedio 2020")
    ax.set_title("Brecha de Genero en Escolaridad — Top 10 Estados (2020)", fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUT}4_brecha_genero.png", dpi=150)
    plt.close()
    print("grafica 4 guardada")


def grafica_abandono():
    # evolucion de la tasa de abandono en secundaria desde el 2000
    df = pd.read_sql("""
        SELECT h.entidad, h.año, h.tasa, e.nivel_rezago
        FROM historico_abandono h
        JOIN estados e ON h.entidad = e.entidad
    """, conn())

    fig, ax = plt.subplots(figsize=(10, 6))

    nacional = df.groupby('año')['tasa'].mean().reset_index()
    ax.plot(nacional['año'], nacional['tasa'], color='navy',
            linewidth=3, linestyle='--', label='Promedio nacional', zorder=5)

    for estado in ['Chiapas', 'Guerrero', 'Oaxaca', 'Ciudad de México', 'Yucatán']:
        sub = df[df['entidad'] == estado]
        nivel = sub['nivel_rezago'].iloc[0]
        ax.plot(sub['año'], sub['tasa'],
                color=COLORES[nivel], marker='o', linewidth=1.8, label=estado)

    ax.set_xticks([2000, 2010, 2020, 2023])
    ax.set_xlabel("Año")
    ax.set_ylabel("Tasa de abandono escolar (%)")
    ax.set_title("Evolucion de la Tasa de Abandono Escolar en Secundaria", fontweight='bold')
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{OUT}5_abandono.png", dpi=150)
    plt.close()
    print("grafica 5 guardada")


def grafica_algoritmos():
    # medimos el tiempo de cada algoritmo con distintos tamaños de lista
    # para demostrar la diferencia entre O(n^2) y O(n log n)

    def bubble(lst):
        lst = lst.copy()
        n = len(lst)
        for i in range(n):
            for j in range(n - i - 1):
                if lst[j] > lst[j+1]:
                    lst[j], lst[j+1] = lst[j+1], lst[j]
        return lst

    def quick(lst):
        if len(lst) <= 1:
            return lst
        p = lst[len(lst) // 2]
        return quick([x for x in lst if x < p]) + [x for x in lst if x == p] + quick([x for x in lst if x > p])

    def merge(lst):
        if len(lst) <= 1:
            return lst
        m = len(lst) // 2
        l, r = merge(lst[:m]), merge(lst[m:])
        res, i, j = [], 0, 0
        while i < len(l) and j < len(r):
            if l[i] <= r[j]:
                res.append(l[i]); i += 1
            else:
                res.append(r[j]); j += 1
        return res + l[i:] + r[j:]

    tamaños = [10, 50, 100, 200, 500]
    t_bubble, t_quick, t_merge = [], [], []

    for n in tamaños:
        datos = [random.random() for _ in range(n)]
        t0 = time.perf_counter(); bubble(datos); t_bubble.append((time.perf_counter()-t0)*1000)
        t0 = time.perf_counter(); quick(datos);  t_quick.append((time.perf_counter()-t0)*1000)
        t0 = time.perf_counter(); merge(datos);  t_merge.append((time.perf_counter()-t0)*1000)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(tamaños, t_bubble, 'o-', color='#E74C3C', label='Bubble Sort O(n²)')
    ax.plot(tamaños, t_quick,  's-', color='#27AE60', label='Quick Sort O(n log n)')
    ax.plot(tamaños, t_merge,  '^-', color='#2980B9', label='Merge Sort O(n log n)')
    ax.set_xlabel("Tamaño del dataset (n)")
    ax.set_ylabel("Tiempo (ms)")
    ax.set_title("Comparacion de Algoritmos de Ordenamiento", fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUT}6_algoritmos.png", dpi=150)
    plt.close()
    print("grafica 6 guardada")


if __name__ == "__main__":
    print("generando graficas...\n")
    grafica_ranking_grado()
    grafica_dispersion()
    grafica_evolucion()
    grafica_brecha_genero()
    grafica_abandono()
    grafica_algoritmos()
    print(f"\nlisto, 6 graficas guardadas en {OUT}") 