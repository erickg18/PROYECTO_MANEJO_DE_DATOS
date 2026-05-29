import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import os

DB_PATH = "data/rezago_educativo.db"
OUT     = "output/"
os.makedirs(OUT, exist_ok=True)

def _conn():
    return sqlite3.connect(DB_PATH)

# ── Paleta y estilo ──────────────────────────────────────
COLORES_REZAGO = {'Alto': '#E74C3C', 'Medio': '#F39C12', 'Bajo': '#27AE60'}
sns.set_theme(style="whitegrid", font_scale=1.1)

# ── Gráfica 1: Ranking de estados por grado promedio 2020 ─

def grafica_ranking_grado():
    df = pd.read_sql("""
        SELECT e.entidad, e.nivel_rezago, i.grado_promedio
        FROM estados e JOIN indicadores_2020 i ON e.entidad = i.entidad
        ORDER BY i.grado_promedio ASC
    """, _conn())

    colores = [COLORES_REZAGO[r] for r in df['nivel_rezago']]
    fig, ax = plt.subplots(figsize=(10, 11))
    bars = ax.barh(df['entidad'], df['grado_promedio'], color=colores, edgecolor='white')
    ax.axvline(df['grado_promedio'].mean(), color='navy', linestyle='--', linewidth=1.5,
               label=f"Promedio nacional: {df['grado_promedio'].mean():.2f}")
    ax.set_xlabel("Grado promedio de escolaridad (2020)")
    ax.set_title("Grado Promedio de Escolaridad por Estado — México 2020", fontweight='bold', pad=12)
    parches = [mpatches.Patch(color=v, label=k) for k, v in COLORES_REZAGO.items()]
    ax.legend(handles=parches + [plt.Line2D([0],[0],color='navy',linestyle='--',label='Promedio nacional')],
              loc='lower right')
    plt.tight_layout()
    plt.savefig(f"{OUT}1_ranking_grado.png", dpi=150)
    plt.close()
    print("✓ Gráfica 1 guardada: 1_ranking_grado.png")

# ── Gráfica 2: Analfabetismo vs Grado promedio ───────────

def grafica_dispersion():
    df = pd.read_sql("""
        SELECT e.entidad, e.nivel_rezago,
               i.pct_analfabeta, i.grado_promedio
        FROM estados e JOIN indicadores_2020 i ON e.entidad = i.entidad
    """, _conn())

    fig, ax = plt.subplots(figsize=(10, 7))
    for nivel, grupo in df.groupby('nivel_rezago'):
        ax.scatter(grupo['grado_promedio'], grupo['pct_analfabeta'],
                   color=COLORES_REZAGO[nivel], s=100, label=nivel, zorder=3)

    # Etiquetas para los extremos
    for _, fila in df[df['pct_analfabeta'] > 5].iterrows():
        ax.annotate(fila['entidad'].split(' ')[0],
                    (fila['grado_promedio'], fila['pct_analfabeta']),
                    textcoords="offset points", xytext=(6, 3), fontsize=8)

    ax.set_xlabel("Grado promedio de escolaridad 2020")
    ax.set_ylabel("% Analfabetismo")
    ax.set_title("Relación entre Escolaridad y Analfabetismo por Estado", fontweight='bold')
    ax.legend(title="Nivel de rezago")
    plt.tight_layout()
    plt.savefig(f"{OUT}2_dispersion.png", dpi=150)
    plt.close()
    print("✓ Gráfica 2 guardada: 2_dispersion.png")

# ── Gráfica 3: Evolución histórica del grado promedio ────

def grafica_evolucion():
    df = pd.read_sql("""
        SELECT entidad, anio, grado FROM historico_grado
        WHERE sexo = 'Total'
    """, _conn())

    fig, ax = plt.subplots(figsize=(10, 6))

    estados_destacados = ['Chiapas', 'Oaxaca', 'Guerrero',
                          'Ciudad de México', 'Nuevo León']
    df_all = df.groupby('anio')['grado'].mean().reset_index()
    ax.plot(df_all['anio'], df_all['grado'], color='navy',
            linewidth=3, linestyle='--', label='Promedio nacional', zorder=5)

    rezago = pd.read_sql("SELECT entidad, nivel_rezago FROM estados", _conn())
    df = df.merge(rezago, on='entidad')

    for estado in estados_destacados:
        sub = df[df['entidad'] == estado]
        nivel = sub['nivel_rezago'].iloc[0]
        ax.plot(sub['anio'], sub['grado'],
                color=COLORES_REZAGO[nivel], marker='o',
                linewidth=1.8, label=estado)

    ax.set_xticks([2010, 2015, 2020])
    ax.set_xlabel("Año")
    ax.set_ylabel("Grado promedio de escolaridad")
    ax.set_title("Evolución del Grado Promedio de Escolaridad 2010–2020", fontweight='bold')
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{OUT}3_evolucion.png", dpi=150)
    plt.close()
    print("✓ Gráfica 3 guardada: 3_evolucion.png")

# ── Gráfica 4: Brecha de género en rezago alto ───────────

def grafica_brecha_genero():
    df = pd.read_sql("""
        SELECT h.entidad,
               MAX(CASE WHEN sexo='Hombres' THEN grado END) as hombres,
               MAX(CASE WHEN sexo='Mujeres' THEN grado END) as mujeres
        FROM historico_grado h
        JOIN estados e ON h.entidad = e.entidad
        WHERE h.anio = 2020
        GROUP BY h.entidad
        ORDER BY (MAX(CASE WHEN sexo='Hombres' THEN grado END) -
                  MAX(CASE WHEN sexo='Mujeres' THEN grado END)) DESC
        LIMIT 10
    """, _conn())

    x = range(len(df))
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar([i - 0.2 for i in x], df['hombres'], width=0.4,
           color='#2980B9', label='Hombres')
    ax.bar([i + 0.2 for i in x], df['mujeres'], width=0.4,
           color='#E91E8C', label='Mujeres')
    ax.set_xticks(list(x))
    ax.set_xticklabels([e.split(' ')[0] for e in df['entidad']], rotation=30, ha='right')
    ax.set_ylabel("Grado promedio 2020")
    ax.set_title("Brecha de Género en Escolaridad — Top 10 Estados (2020)", fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUT}4_brecha_genero.png", dpi=150)
    plt.close()
    print("✓ Gráfica 4 guardada: 4_brecha_genero.png")

# ── Gráfica 5: Abandono escolar histórico ────────────────

def grafica_abandono():
    df = pd.read_sql("""
        SELECT h.entidad, h.anio, h.tasa, e.nivel_rezago
        FROM historico_abandono h
        JOIN estados e ON h.entidad = e.entidad
    """, _conn())

    fig, ax = plt.subplots(figsize=(10, 6))
    nacional = df.groupby('anio')['tasa'].mean().reset_index()
    ax.plot(nacional['anio'], nacional['tasa'], color='navy',
            linewidth=3, linestyle='--', label='Promedio nacional', zorder=5)

    for estado in ['Chiapas', 'Guerrero', 'Oaxaca', 'Ciudad de México', 'Yucatán']:
        sub = df[df['entidad'] == estado]
        nivel = sub['nivel_rezago'].iloc[0]
        ax.plot(sub['anio'], sub['tasa'],
                color=COLORES_REZAGO[nivel], marker='o',
                linewidth=1.8, label=estado)

    ax.set_xticks([2000, 2010, 2020, 2023])
    ax.set_xlabel("Año")
    ax.set_ylabel("Tasa de abandono escolar (%)")
    ax.set_title("Evolución de la Tasa de Abandono Escolar en Secundaria", fontweight='bold')
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig(f"{OUT}5_abandono.png", dpi=150)
    plt.close()
    print("✓ Gráfica 5 guardada: 5_abandono.png")

# ── Gráfica 6: Comparación de tiempos de algoritmos ─────

def grafica_algoritmos():
    import time, random

    def bubble(lst):
        lst = lst.copy()
        n = len(lst)
        for i in range(n):
            for j in range(n-i-1):
                if lst[j] > lst[j+1]: lst[j],lst[j+1]=lst[j+1],lst[j]
        return lst

    def quick(lst):
        if len(lst)<=1: return lst
        p=lst[len(lst)//2]
        return quick([x for x in lst if x<p])+[x for x in lst if x==p]+quick([x for x in lst if x>p])

    def merge(lst):
        if len(lst)<=1: return lst
        m=len(lst)//2
        l,r=merge(lst[:m]),merge(lst[m:])
        res,i,j=[],0,0
        while i<len(l) and j<len(r):
            if l[i]<=r[j]: res.append(l[i]);i+=1
            else: res.append(r[j]);j+=1
        return res+l[i:]+r[j:]

    tamanios = [10, 50, 100, 200, 500]
    t_bubble, t_quick, t_merge = [], [], []

    for n in tamanios:
        datos = [random.random() for _ in range(n)]
        t0=time.perf_counter(); bubble(datos); t_bubble.append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter(); quick(datos);  t_quick.append((time.perf_counter()-t0)*1000)
        t0=time.perf_counter(); merge(datos);  t_merge.append((time.perf_counter()-t0)*1000)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(tamanios, t_bubble, 'o-', color='#E74C3C', label='Bubble Sort O(n²)')
    ax.plot(tamanios, t_quick,  's-', color='#27AE60', label='Quick Sort O(n log n)')
    ax.plot(tamanios, t_merge,  '^-', color='#2980B9', label='Merge Sort O(n log n)')
    ax.set_xlabel("Tamaño del dataset (n)")
    ax.set_ylabel("Tiempo (ms)")
    ax.set_title("Comparación de Algoritmos de Ordenamiento", fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUT}6_algoritmos.png", dpi=150)
    plt.close()
    print("✓ Gráfica 6 guardada: 6_algoritmos.png")


if __name__ == "__main__":
    print("Generando visualizaciones...\n")
    grafica_ranking_grado()
    grafica_dispersion()
    grafica_evolucion()
    grafica_brecha_genero()
    grafica_abandono()
    grafica_algoritmos()
    print(f"\n✅ 6 gráficas guardadas en /{OUT}")