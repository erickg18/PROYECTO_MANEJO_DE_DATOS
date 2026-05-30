import pandas as pd

# clasificamos las columnas del dataset por tipo de dato y tambien clasificamos los estados segun su nivel de rezago

def clasificar_columnas(df):
    resultado = {
        'categoricas': [],
        'numericas_continuas': [],
        'numericas_discretas': []
    }

    for col in df.columns:
        if df[col].dtype == object or col == 'entidad' or col == 'nivel_rezago':
            resultado['categoricas'].append(col)
        elif df[col].dtype in ['int64', 'int32']:
            resultado['numericas_discretas'].append(col)
        else:
            resultado['numericas_continuas'].append(col)

    return resultado


def resumen_por_tipo(df, clasificacion):
    print("\nCLASIFICACION DE VARIABLES")
    print("=" * 50)

    print(f"\nCategoricas ({len(clasificacion['categoricas'])}):")
    for col in clasificacion['categoricas']:
        print(f"  {col}: {df[col].nunique()} valores unicos")

    print(f"\nNumericas continuas ({len(clasificacion['numericas_continuas'])}):")
    for col in clasificacion['numericas_continuas']:
        print(f"  {col}: min={df[col].min():.2f}, max={df[col].max():.2f}, media={df[col].mean():.2f}")

    print(f"\nNumericas discretas ({len(clasificacion['numericas_discretas'])}):")
    for col in clasificacion['numericas_discretas']:
        print(f"  {col}: min={df[col].min():,}, max={df[col].max():,}, media={df[col].mean():,.0f}")


def clasificar_entidades_por_rezago(df):
    # clasificamos cada estado segun su grado promedio 2020
    # los umbrales los definimos con base en lo que marca el INEGI para rezago educativo

    def nivel_rezago(grado):
        if grado < 8.5:
            return 'Alto'
        elif grado < 9.5:
            return 'Medio'
        else:
            return 'Bajo'

    df = df.copy()
    df['nivel_rezago'] = df['grado_2020_total'].apply(nivel_rezago)

    # agrupamos para ver el resumen por nivel
    resumen = df.groupby('nivel_rezago').agg(
        num_estados    = ('entidad', 'count'),
        grado_promedio = ('grado_2020_total', 'mean'),
        pct_analfabeta = ('pct_analfabeta', 'mean'),
        abandono_2023  = ('abandono_sec_2023', 'mean')
    ).round(2)

    print("\nCLASIFICACION POR NIVEL DE REZAGO")
    print("=" * 50)
    print(resumen.to_string())

    # mostramos cuales estados quedaron en rezago alto
    estados_alto = df[df['nivel_rezago'] == 'Alto']['entidad'].tolist()
    print(f"\nestados con rezago alto ({len(estados_alto)}):")
    for e in estados_alto:
        print(f"  - {e}")

    return df


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # paso 1: ver que tipos de variables tenemos
    clasificacion = clasificar_columnas(df)
    resumen_por_tipo(df, clasificacion)

    # paso 2: clasificar los estados
    df = clasificar_entidades_por_rezago(df)

    # guardamos el csv con la columna nueva de nivel_rezago
    df.to_csv("data/clean/rezago_limpio.csv", index=False)
    print("\ndataset guardado con la columna nivel_rezago")