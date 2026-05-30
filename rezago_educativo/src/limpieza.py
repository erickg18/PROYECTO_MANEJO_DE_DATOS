import pandas as pd
import os

# Hacemos limpieza y unimos los 3 datasets de INEGI (csv)
# Como cada excel tiene un formato diferente, hay una funcion por cada uno:

def limpiar_alfabetismo(ruta):
    # este tiene 5 filas de header institucional antes de los datos reales
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=5, engine='openpyxl')
    df.columns = ['entidad', 'total', 'alfabeta', 'analfabeta', 'no_especificado']

    # quitamos filas vacias y las notas al pie
    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'INEGI', 'La información', 'Nota'))]
    df = df[df['entidad'].astype(str).str.strip() != '']

    # calculamos el % de analfabetismo nosotros
    df['pct_analfabeta'] = (df['analfabeta'] / df['total'] * 100).round(2)

    df = df[['entidad', 'total', 'alfabeta', 'analfabeta', 'pct_analfabeta']].reset_index(drop=True)
    print(f"alfabetismo: {len(df)} estados cargados")
    return df


def limpiar_grado_promedio(ruta):
    # este excel tiene doble encabezado (año + sexo)
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=6, engine='openpyxl')

    # ponemos los nombres manualmente porque el doble header confunde a pandas
    df.columns = [
        'entidad',
        'grado_2010_total', 'grado_2010_hombres', 'grado_2010_mujeres',
        'grado_2015_total', 'grado_2015_hombres', 'grado_2015_mujeres',
        'grado_2020_total', 'grado_2020_hombres', 'grado_2020_mujeres',
    ]

    # la primera fila quedó como "Total / Hombres / Mujeres", la borramos
    df = df.iloc[1:]

    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'INEGI', 'Nota', 'La información'))]
    df = df[df['entidad'].astype(str).str.strip() != '']
    df = df.reset_index(drop=True)

    print(f"grado promedio: {len(df)} estados cargados")
    return df


def limpiar_abandono(ruta):
    # este tiene una fila por estado y por nivel educativo
    # nosotros solo queremos secundaria para el analisis de rezago educativo
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=5, engine='openpyxl')
    df.columns = [
        'entidad', 'nivel',
        'a_2000', 'a_2005', 'a_2010', 'a_2015',
        'a_2020', 'a_2021', 'a_2022', 'a_2023'
    ]

    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'SEP', 'Nota', 'El 5', 'La información'))]
    df = df[df['entidad'].astype(str).str.strip() != '']

    # filtramos solo secundaria
    df_sec = df[df['nivel'].astype(str).str.contains('Secundaria', na=False)].copy()
    df_sec = df_sec[['entidad', 'a_2000', 'a_2010', 'a_2020', 'a_2023']].copy()
    df_sec.columns = ['entidad', 'abandono_sec_2000', 'abandono_sec_2010',
                      'abandono_sec_2020', 'abandono_sec_2023']
    df_sec = df_sec.reset_index(drop=True)

    print(f"abandono escolar: {len(df_sec)} estados cargados")
    return df_sec


def construir_dataset_maestro(ruta_alfa, ruta_grado, ruta_abandono, ruta_salida):
    # cargamos y limpiamos los 3 archivos
    df_alfa     = limpiar_alfabetismo(ruta_alfa)
    df_grado    = limpiar_grado_promedio(ruta_grado)
    df_abandono = limpiar_abandono(ruta_abandono)

    # normalizamos el nombre de los estados antes del merge
    for df in [df_alfa, df_grado, df_abandono]:
        df['entidad'] = df['entidad'].astype(str).str.strip()

    # unimos todo por entidad federativa
    resultado = df_alfa.merge(df_grado, on='entidad', how='inner')
    resultado = resultado.merge(df_abandono, on='entidad', how='inner')

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    resultado.to_csv(ruta_salida, index=False, encoding='utf-8')

    print(f"\ndataset final: {len(resultado)} estados, {len(resultado.columns)} columnas")
    print(f"guardado en {ruta_salida}")
    return resultado


if __name__ == "__main__":
    df = construir_dataset_maestro(
        ruta_alfa     = "data/raw/alfabetismo.xlsx",
        ruta_grado    = "data/raw/grado_promedio.xlsx",
        ruta_abandono = "data/raw/abandono.xlsx",
        ruta_salida   = "data/clean/rezago_limpio.csv"
    )
    print("\nprimeras filas:")
    print(df.head().to_string(index=False))
    print("\ncolumnas:", list(df.columns)) 