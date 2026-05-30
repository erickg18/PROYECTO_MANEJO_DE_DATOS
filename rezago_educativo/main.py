from src.diccionario_datos import imprimir_diccionario, exportar_diccionario_csv
from src.limpieza      import construir_dataset_maestro
from src.clasificacion import clasificar_columnas, resumen_por_tipo, clasificar_entidades_por_rezago
from src.ordenamiento  import comparar_algoritmos, ranking_estados
from src.busqueda      import busqueda_secuencial, busqueda_binaria, busqueda_patron, HashTableEstados, comparar_busquedas
from src.database      import crear_base_de_datos, consultas_demo
from visualizaciones.graficas import (grafica_ranking_grado, grafica_dispersion,
                                       grafica_evolucion, grafica_brecha_genero,
                                       grafica_abandono, grafica_algoritmos)
import pandas as pd

# rutas de los archivos
RAW_ALFA     = "data/raw/alfabetismo.xlsx"
RAW_GRADO    = "data/raw/grado_promedio.xlsx"
RAW_ABANDONO = "data/raw/abandono.xlsx"
CLEAN        = "data/clean/rezago_limpio.csv"

if __name__ == "__main__":

    print("=" * 60)
    print("   ANÁLISIS DE REZAGO EDUCATIVO EN MÉXICO")
    print("   Manejo de Datos — Proyecto Final")
    print("=" * 60)

    # mostramos y exportamos el diccionario de datos
    imprimir_diccionario()
    exportar_diccionario_csv()

    # unidad 1 - fuentes de información
    print("\n--- UNIDAD 1: Fuentes de información ---")
    df = construir_dataset_maestro(RAW_ALFA, RAW_GRADO, RAW_ABANDONO, CLEAN)
    clasificacion = clasificar_columnas(df)
    resumen_por_tipo(df, clasificacion)
    df = clasificar_entidades_por_rezago(df)

    # unidad 2 - algoritmos de ordenamiento
    print("\n--- UNIDAD 2: Algoritmos de ordenamiento ---")
    comparar_algoritmos(df, 'grado_2020_total')
    comparar_algoritmos(df, 'pct_analfabeta')
    ranking_estados(df, 'grado_2020_total', ascendente=True,  top=5)
    ranking_estados(df, 'pct_analfabeta',   ascendente=False, top=5)

    # unidad 3 - algoritmos de búsqueda
    print("\n--- UNIDAD 3: Algoritmos de búsqueda ---")
    lista_ord = sorted(zip(df['grado_2020_total'], df['entidad']))

    print("\n[3.1] búsqueda secuencial - Chiapas:")
    res = busqueda_secuencial(df, 'entidad', 'Chiapas')
    for r in res:
        print(f"  grado 2020: {r['grado_2020_total']} | analfabetismo: {r['pct_analfabeta']}%")

    print("\n[3.2] búsqueda binaria - estados con grado ~9.5 (+-0.2):")
    for valor, estado in sorted(busqueda_binaria(lista_ord, 9.5, 0.2)):
        print(f"  {estado:<30} {valor}")

    print("\n[3.3] regex - estados con 'San' o 'Baja':")
    for _, f in busqueda_patron(df, 'entidad', r'San|Baja').iterrows():
        print(f"  {f['entidad']}")

    ht = HashTableEstados()
    ht.cargar_desde_df(df)
    print("\n[3.5] hash table - Oaxaca, Nuevo León, Chiapas:")
    for estado in ['Oaxaca', 'Nuevo León', 'Chiapas']:
        d = ht.buscar(estado)
        if d:
            print(f"  {estado}: grado={d['grado_2020_total']} | analfabetismo={d['pct_analfabeta']}%")

    comparar_busquedas(df, 'Oaxaca')

    # unidad 5 - base de datos
    print("\n--- UNIDAD 5: Base de datos SQLite ---")
    crear_base_de_datos(df)
    consultas_demo()

    # generamos todas las graficas
    print("\n--- Visualizaciones ---")
    grafica_ranking_grado()
    grafica_dispersion()
    grafica_evolucion()
    grafica_brecha_genero()
    grafica_abandono()
    grafica_algoritmos()

    print("\n" + "=" * 60)
    print("   proyecto completado")
    print("   gráficas guardadas en /output/")
    print("=" * 60)