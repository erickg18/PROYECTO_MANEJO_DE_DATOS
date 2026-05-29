import pandas as pd

def clasificar_columnas(df: pd.DataFrame) -> dict:
    clasificacion = {
        'categoricas':         [],
        'numericas_continuas': [],
        'numericas_discretas': []
    }
    for col in df.columns:
        if df[col].dtype == object or col == 'entidad' or col == 'nivel_rezago':
            clasificacion['categoricas'].append(col)
        elif df[col].dtype in ['int64', 'int32']:
            clasificacion['numericas_discretas'].append(col)
        else:
            clasificacion['numericas_continuas'].append(col)
    return clasificacion


def resumen_por_tipo(df: pd.DataFrame, clasificacion: dict) -> None:
    """Imprime un resumen estadístico por tipo de variable."""

    print("\n📊 CLASIFICACIÓN DE VARIABLES")
    print("=" * 50)

    print(f"\n🔤 Categóricas ({len(clasificacion['categoricas'])}):")
    for col in clasificacion['categoricas']:
        print(f"   • {col}: {df[col].nunique()} valores únicos")

    print(f"\n📈 Numéricas continuas ({len(clasificacion['numericas_continuas'])}):")
    for col in clasificacion['numericas_continuas']:
        print(f"   • {col}: min={df[col].min():.2f}, max={df[col].max():.2f}, media={df[col].mean():.2f}")

    print(f"\n🔢 Numéricas discretas ({len(clasificacion['numericas_discretas'])}):")
    for col in clasificacion['numericas_discretas']:
        print(f"   • {col}: min={df[col].min():,}, max={df[col].max():,}, media={df[col].mean():,.0f}")


def clasificar_entidades_por_rezago(df: pd.DataFrame) -> pd.DataFrame:
    """
    Unidad 1.2 — Manejo del contenido demográfico y educativo.
    Clasifica cada estado en nivel de rezago: Alto, Medio o Bajo
    según su grado promedio de escolaridad 2020.
    """
    def nivel_rezago(grado):
        if grado < 8.5:
            return 'Alto'
        elif grado < 9.5:
            return 'Medio'
        else:
            return 'Bajo'

    df = df.copy()
    df['nivel_rezago'] = df['grado_2020_total'].apply(nivel_rezago)

    resumen = df.groupby('nivel_rezago').agg(
        num_estados   = ('entidad', 'count'),
        grado_promedio = ('grado_2020_total', 'mean'),
        pct_analfabeta = ('pct_analfabeta', 'mean'),
        abandono_2023  = ('abandono_sec_2023', 'mean')
    ).round(2)

    print("\n🗂️  CLASIFICACIÓN POR NIVEL DE REZAGO EDUCATIVO")
    print("=" * 50)
    print(resumen.to_string())
    print()

    estados_alto = df[df['nivel_rezago'] == 'Alto']['entidad'].tolist()
    print(f"⚠️  Estados con rezago ALTO ({len(estados_alto)}):")
    for e in estados_alto:
        print(f"   • {e}")

    return df


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # 1. Clasificar columnas por tipo
    clasificacion = clasificar_columnas(df)
    resumen_por_tipo(df, clasificacion)

    # 2. Clasificar estados por nivel de rezago
    df = clasificar_entidades_por_rezago(df)

    # Guardar con la nueva columna
    df.to_csv("data/clean/rezago_limpio.csv", index=False)
    print("✓ Dataset actualizado con columna 'nivel_rezago'")
