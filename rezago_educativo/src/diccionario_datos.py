import pandas as pd
import os

def obtener_diccionario() -> dict:
    """Retorna el diccionario de datos completo del proyecto."""

    return {
        'estados': [
            {'variable': 'id',           'tipo': 'Entero',  'descripcion': 'Identificador único del estado',                        'valores': '1 – 32'},
            {'variable': 'entidad',      'tipo': 'Texto',   'descripcion': 'Nombre oficial de la entidad federativa',               'valores': 'Aguascalientes, Chiapas...'},
            {'variable': 'nivel_rezago', 'tipo': 'Texto',   'descripcion': 'Clasificación por grado promedio 2020',                 'valores': 'Alto, Medio, Bajo'},
        ],
        'indicadores_2020': [
            {'variable': 'entidad',        'tipo': 'Texto',    'descripcion': 'Clave foránea a tabla estados',                      'valores': '—'},
            {'variable': 'total_pob',      'tipo': 'Entero',   'descripcion': 'Población de 15 años y más',                        'valores': '556,272 – 12,862,124'},
            {'variable': 'pct_analfabeta', 'tipo': 'Decimal',  'descripcion': 'Porcentaje de población analfabeta',                 'valores': '1.42% – 13.69%'},
            {'variable': 'grado_promedio', 'tipo': 'Decimal',  'descripcion': 'Grado promedio de escolaridad 2020',                 'valores': '7.78 – 11.48'},
        ],
        'historico_grado': [
            {'variable': 'entidad', 'tipo': 'Texto',   'descripcion': 'Clave foránea a tabla estados',                             'valores': '—'},
            {'variable': 'anio',    'tipo': 'Entero',  'descripcion': 'Año censal',                                                'valores': '2010, 2015, 2020'},
            {'variable': 'sexo',    'tipo': 'Texto',   'descripcion': 'Desagregación por sexo',                                    'valores': 'Total, Hombres, Mujeres'},
            {'variable': 'grado',   'tipo': 'Decimal', 'descripcion': 'Grado promedio de escolaridad',                             'valores': '6.28 – 11.67'},
        ],
        'historico_abandono': [
            {'variable': 'entidad', 'tipo': 'Texto',   'descripcion': 'Clave foránea a tabla estados',                             'valores': '—'},
            {'variable': 'anio',    'tipo': 'Entero',  'descripcion': 'Ciclo escolar de referencia',                               'valores': '2000, 2010, 2020, 2023'},
            {'variable': 'tasa',    'tipo': 'Decimal', 'descripcion': 'Tasa de abandono escolar en secundaria (%)',                'valores': '-0.9 – 12.0'},
        ],
    }

def imprimir_diccionario():
    diccionario = obtener_diccionario()

    print("\n" + "=" * 65)
    print("   📖 DICCIONARIO DE DATOS")
    print("   Proyecto: Análisis de Rezago Educativo en México")
    print("   Fuente: INEGI / SEP — 32 entidades federativas")
    print("=" * 65)

    for tabla, variables in diccionario.items():
        print(f"\n📋 Tabla: {tabla}")
        print("-" * 65)
        df = pd.DataFrame(variables)
        print(df.to_string(index=False))

    print("\n📌 Notas metodológicas:")
    print("-" * 65)
    notas = [
        ("Rezago Alto",    "Grado promedio < 8.5 (no completó secundaria)"),
        ("Rezago Medio",   "Grado promedio entre 8.5 y 9.5"),
        ("Rezago Bajo",    "Grado promedio > 9.5"),
        ("Tasa negativa",  "Más alumnos al final del ciclo que al inicio (reinscripciones tardías)"),
        ("Población obj.", "Personas de 15 años y más"),
    ]
    for concepto, definicion in notas:
        print(f"   • {concepto:<18} {definicion}")

def exportar_diccionario_csv(ruta_salida: str = "output/diccionario_datos.csv"):
    """Exporta el diccionario completo a CSV."""
    diccionario = obtener_diccionario()
    filas = []
    for tabla, variables in diccionario.items():
        for v in variables:
            filas.append({'tabla': tabla, **v})

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    df = pd.DataFrame(filas)
    df.to_csv(ruta_salida, index=False, encoding='utf-8')
    print(f"\n✓ Diccionario exportado en: {ruta_salida}")

if __name__ == "__main__":
    imprimir_diccionario()
    exportar_diccionario_csv()