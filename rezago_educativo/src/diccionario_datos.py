import pandas as pd
import os

# diccionario de datos del proyecto
# describe cada variable de las 4 tablas de la base de datos

def obtener_diccionario():
    return {
        'estados': [
            {'variable': 'id',           'tipo': 'Entero', 'descripcion': 'id unico del estado',                     'valores': '1 - 32'},
            {'variable': 'entidad',      'tipo': 'Texto',  'descripcion': 'nombre oficial de la entidad federativa', 'valores': 'Aguascalientes, Chiapas...'},
            {'variable': 'nivel_rezago', 'tipo': 'Texto',  'descripcion': 'clasificacion segun grado promedio 2020', 'valores': 'Alto, Medio, Bajo'},
        ],
        'indicadores_2020': [
            {'variable': 'entidad',        'tipo': 'Texto',   'descripcion': 'llave foranea a tabla estados',        'valores': '-'},
            {'variable': 'total_pob',      'tipo': 'Entero',  'descripcion': 'poblacion de 15 años y mas',           'valores': '556272 - 12862124'},
            {'variable': 'pct_analfabeta', 'tipo': 'Decimal', 'descripcion': 'porcentaje de poblacion analfabeta',   'valores': '1.42% - 13.69%'},
            {'variable': 'grado_promedio', 'tipo': 'Decimal', 'descripcion': 'grado promedio de escolaridad 2020',   'valores': '7.78 - 11.48'},
        ],
        'historico_grado': [
            {'variable': 'entidad', 'tipo': 'Texto',   'descripcion': 'llave foranea a tabla estados',               'valores': '-'},
            {'variable': 'año',    'tipo': 'Entero',  'descripcion': 'anio censal',                                 'valores': '2010, 2015, 2020'},
            {'variable': 'sexo',    'tipo': 'Texto',   'descripcion': 'desagregacion por sexo',                      'valores': 'Total, Hombres, Mujeres'},
            {'variable': 'grado',   'tipo': 'Decimal', 'descripcion': 'grado promedio de escolaridad',               'valores': '6.28 - 11.67'},
        ],
        'historico_abandono': [
            {'variable': 'entidad', 'tipo': 'Texto',   'descripcion': 'llave foranea a tabla estados',               'valores': '-'},
            {'variable': 'año',    'tipo': 'Entero',  'descripcion': 'ciclo escolar de referencia',                 'valores': '2000, 2010, 2020, 2023'},
            {'variable': 'tasa',    'tipo': 'Decimal', 'descripcion': 'tasa de abandono en secundaria (%)',          'valores': '-0.9 - 12.0'},
        ],
    }


def imprimir_diccionario():
    diccionario = obtener_diccionario()

    print("\n" + "=" * 60)
    print("diccionario de datos")
    print("proyecto: analisis de rezago educativo en mexico")
    print("fuente: INEGI / SEP - 32 entidades federativas")
    print("=" * 60)

    for tabla, variables in diccionario.items():
        print(f"\ntabla: {tabla}")
        print("-" * 60)
        df = pd.DataFrame(variables)
        print(df.to_string(index=False))

    print("\nnotas:")
    print("-" * 60)
    notas = [
        ("Rezago Alto",   "grado promedio < 8.5, no completo secundaria"),
        ("Rezago Medio",  "grado promedio entre 8.5 y 9.5"),
        ("Rezago Bajo",   "grado promedio > 9.5"),
        ("tasa negativa", "mas alumnos al final que al inicio del ciclo (reinscripciones tardias)"),
        ("poblacion obj", "personas de 15 años y mas"),
    ]
    for concepto, definicion in notas:
        print(f"  {concepto:<16} {definicion}")


def exportar_diccionario_csv(ruta="output/diccionario_datos.csv"):
    # juntamos todo en un solo dataframe y lo exportamos
    diccionario = obtener_diccionario()
    filas = []
    for tabla, variables in diccionario.items():
        for v in variables:
            filas.append({'tabla': tabla, **v})

    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    df = pd.DataFrame(filas)
    df.to_csv(ruta, index=False, encoding='utf-8')
    print(f"diccionario exportado en {ruta}")


if __name__ == "__main__":
    imprimir_diccionario()
    exportar_diccionario_csv()