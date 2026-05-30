import pandas as pd
import time

# implementacion de los 3 algoritmos de ordenamiento desde cero
# trabajamos con listas de tuplas (valor, nombre_estado)

def bubble_sort(lista):
    # el mas sencillo pero el mas lento, O(n^2)
    lst = lista.copy()
    n = len(lst)
    for i in range(n):
        for j in range(0, n - i - 1):
            if lst[j][0] > lst[j + 1][0]:
                lst[j], lst[j + 1] = lst[j + 1], lst[j]
    return lst


def quick_sort(lista):
    # divide por pivote y se llama recursivamente, O(n log n) en promedio
    if len(lista) <= 1:
        return lista
    pivote = lista[len(lista) // 2][0]
    izq    = [x for x in lista if x[0] < pivote]
    medio  = [x for x in lista if x[0] == pivote]
    der    = [x for x in lista if x[0] > pivote]
    return quick_sort(izq) + medio + quick_sort(der)


def merge_sort(lista):
    # divide a la mitad, ordena cada parte y las fusiona, O(n log n)
    if len(lista) <= 1:
        return lista
    mid = len(lista) // 2
    izq = merge_sort(lista[:mid])
    der = merge_sort(lista[mid:])
    return _merge(izq, der)


def _merge(izq, der):
    # funcion auxiliar del merge sort, fusiona dos listas ordenadas
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if izq[i][0] <= der[j][0]:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado


def medir_tiempo(func, lista):
    # medimos cuanto tarda cada algoritmo en ms
    inicio = time.perf_counter()
    res = func(lista)
    fin = time.perf_counter()
    return res, round((fin - inicio) * 1000, 4)


def comparar_algoritmos(df, columna):
    # convertimos la columna a lista de tuplas para poder ordenarla
    lista = list(zip(df[columna].tolist(), df['entidad'].tolist()))

    _, t_bubble = medir_tiempo(bubble_sort, lista)
    _, t_quick  = medir_tiempo(quick_sort, lista)
    _, t_merge  = medir_tiempo(merge_sort, lista)

    print(f"\ntiempos de ordenamiento para '{columna}':")
    print("-" * 40)
    print(f"  bubble sort : {t_bubble:.4f} ms")
    print(f"  quick sort  : {t_quick:.4f} ms")
    print(f"  merge sort  : {t_merge:.4f} ms")

    return {'bubble': t_bubble, 'quick': t_quick, 'merge': t_merge}


def ranking_estados(df, columna, ascendente=True, top=10):
    # usamos merge sort para ordenar y mostrar el ranking
    lista = list(zip(df[columna].tolist(), df['entidad'].tolist()))
    ordenada = merge_sort(lista)

    if not ascendente:
        ordenada = ordenada[::-1]

    direccion = 'menor a mayor' if ascendente else 'mayor a menor'
    print(f"\nranking por {columna} ({direccion}):")
    print("-" * 40)
    for i, (valor, estado) in enumerate(ordenada[:top], 1):
        barra = '█' * int(valor * 2) if valor > 0 else ''
        print(f"  {i:2}. {estado:<28} {valor:.2f}  {barra}")

    return pd.DataFrame(ordenada, columns=[columna, 'entidad'])


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # comparamos tiempos con dos columnas distintas
    comparar_algoritmos(df, 'grado_2020_total')
    comparar_algoritmos(df, 'pct_analfabeta')

    # Hacemos como unos "rankings" para ver el grado de los estados.  
    print("\n--- estados con MENOR grado de escolaridad ---")
    ranking_estados(df, 'grado_2020_total', ascendente=True, top=10)

    print("\n--- estados con MAYOR analfabetismo ---")
    ranking_estados(df, 'pct_analfabeta', ascendente=False, top=10)

    print("\n--- estados con MAYOR abandono escolar 2023 ---")
    ranking_estados(df, 'abandono_sec_2023', ascendente=False, top=10)