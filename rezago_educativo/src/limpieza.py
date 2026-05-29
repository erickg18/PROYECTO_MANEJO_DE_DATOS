import pandas as pd
import os

def limpiar_alfabetismo(ruta: str) -> pd.DataFrame:
    """
    Estructura: fila 6 = encabezados, filas 7-38 = datos por estado
    Columnas: Entidad federativa | Total | Alfabeta | Analfabeta | No especificado
    """
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=5, engine='openpyxl')
    df.columns = ['entidad', 'total', 'alfabeta', 'analfabeta', 'no_especificado']

    # Quitamos las filas vacías y notas al pie de página
    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'INEGI', 'La información', 'Nota'))]
    df = df[df['entidad'].astype(str).str.strip() != '']

    # Calcular porcentaje de analfabetismo
    df['pct_analfabeta'] = (df['analfabeta'] / df['total'] * 100).round(2)

    df = df[['entidad', 'total', 'alfabeta', 'analfabeta', 'pct_analfabeta']].reset_index(drop=True)
    print(f"✓ Alfabetismo: {len(df)} entidades")
    return df


def limpiar_grado_promedio(ruta: str) -> pd.DataFrame:
    """
    Estructura: filas 6-7 = encabezados dobles (año + sexo), filas 8+ = datos
    Columnas: Entidad | 2010(Total,H,M) | 2015(Total,H,M) | 2020(Total,H,M)
    """
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=6, engine='openpyxl')

    # La fila 7 tiene los subencabezados (Total, Hombres, Mujeres), la usamos como nombres
    df.columns = [
        'entidad',
        'grado_2010_total', 'grado_2010_hombres', 'grado_2010_mujeres',
        'grado_2015_total', 'grado_2015_hombres', 'grado_2015_mujeres',
        'grado_2020_total', 'grado_2020_hombres', 'grado_2020_mujeres',
    ]

    # Quitamos la primera fila ("Total / Hombres / Mujeres")
    df = df.iloc[1:]

    # Quitamos las filas vacías y notas al pie
    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'INEGI', 'Nota', 'La información'))]
    df = df[df['entidad'].astype(str).str.strip() != '']

    df = df.reset_index(drop=True)
    print(f"✓ Grado promedio: {len(df)} entidades")
    return df


def limpiar_abandono(ruta: str) -> pd.DataFrame:
    """
    Estructura: fila 6 = encabezados, datos por estado Y nivel educativo
    Columnas: Entidad | Nivel | 2000/01 | 2005/06 | ... | 2023/24
    Pivotamos para tener una fila por estado con abandono de secundaria 2023
    """
    df = pd.read_excel(ruta, sheet_name='Tabulado', skiprows=5, engine='openpyxl')
    df.columns = [
        'entidad', 'nivel',
        'a_2000', 'a_2005', 'a_2010', 'a_2015',
        'a_2020', 'a_2021', 'a_2022', 'a_2023'
    ]

    # Quitamos las filas vacías y notas al pie
    df = df[df['entidad'].notna()]
    df = df[~df['entidad'].astype(str).str.startswith(('Fuente', 'SEP', 'Nota', 'El 5', 'La información'))]
    df = df[df['entidad'].astype(str).str.strip() != '']

    # Nos quedamos solo con secundaria (lo que nos importa para analizar el rezago)
    df_sec = df[df['nivel'].astype(str).str.contains('Secundaria', na=False)].copy()
    df_sec = df_sec[['entidad', 'a_2000', 'a_2010', 'a_2020', 'a_2023']].copy()
    df_sec.columns = ['entidad', 'abandono_sec_2000', 'abandono_sec_2010',
                      'abandono_sec_2020', 'abandono_sec_2023']

    df_sec = df_sec.reset_index(drop=True)
    print(f"✓ Abandono escolar (secundaria): {len(df_sec)} entidades")
    return df_sec


def construir_dataset_maestro(
    ruta_alfa: str,
    ruta_grado: str,
    ruta_abandono: str,
    ruta_salida: str
) -> pd.DataFrame:
    """Une los 3 datasets en uno por entidad federativa."""

    df_alfa     = limpiar_alfabetismo(ruta_alfa)
    df_grado    = limpiar_grado_promedio(ruta_grado)
    df_abandono = limpiar_abandono(ruta_abandono)

    # Normalizar nombres de entidad para que el merge funcione bien
    for df in [df_alfa, df_grado, df_abandono]:
        df['entidad'] = df['entidad'].astype(str).str.strip()

    df = df_alfa.merge(df_grado, on='entidad', how='inner')
    df = df.merge(df_abandono, on='entidad', how='inner')

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    df.to_csv(ruta_salida, index=False, encoding='utf-8')

    print(f"\n✓ Dataset maestro: {len(df)} entidades, {len(df.columns)} columnas")
    print(f"  Guardado en: {ruta_salida}")
    return df


if __name__ == "__main__":
    df = construir_dataset_maestro(
        ruta_alfa     = "data/raw/alfabetismo.xlsx",
        ruta_grado    = "data/raw/grado_promedio.xlsx",
        ruta_abandono = "data/raw/abandono.xlsx",
        ruta_salida   = "data/clean/rezago_limpio.csv"
    )
    print("\nVista previa:")
    print(df.to_string(index=False))
    print("\nColumnas finales:")
    print(list(df.columns))