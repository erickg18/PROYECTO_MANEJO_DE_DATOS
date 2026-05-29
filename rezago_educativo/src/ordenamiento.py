import pandas as pd
import time

# ─── Algoritmos ───────────────────────────────────────────

def bubble_sort(lista: list) -> list:
    """O(n²) — Ordenamiento burbuja."""
    lst = lista.copy()
    n = len(lst)
    for i in range(n):
        for j in range(0, n - i - 1):
            if lst[j][0] > lst[j + 1][0]:
                lst[j], lst[j + 1] = lst[j + 1], lst[j]
    return lst

def quick_sort(lista: list) -> list:
    """O(n log n) promedio — Ordenamiento rápido."""
    if len(lista) <= 1:
        return lista
    pivote = lista[len(lista) // 2][0]
    izq    = [x for x in lista if x[0] < pivote]
    medio  = [x for x in lista if x[0] == pivote]
    der    = [x for x in lista if x[0] > pivote]
    return quick_sort(izq) + medio + quick_sort(der)

def merge_sort(lista: list) -> list:
    """O(n log n) — Ordenamiento por mezcla (externo)."""
    if len(lista) <= 1:
        return lista
    mid    = len(lista) // 2
    izq    = merge_sort(lista[:mid])
    der    = merge_sort(lista[mid:])
    return _merge(izq, der)

def _merge(izq, der):
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if izq[i][0] <= der[j][0]:
            resultado.append(izq[i]); i += 1
        else:
            resultado.append(der[j]); j += 1
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    return resultado

# ─── Comparación de tiempos ───────────────────────────────

def medir_tiempo(func, lista):
    inicio = time.perf_counter()
    resultado = func(lista)
    fin = time.perf_counter()
    return resultado, round((fin - inicio) * 1000, 4)

def comparar_algoritmos(df: pd.DataFrame, columna: str) -> dict:
    """Ordena los estados por 'columna' con los 3 algoritmos y compara tiempos."""
    lista = list(zip(df[columna].tolist(), df['entidad'].tolist()))

    _, t_bubble = medir_tiempo(bubble_sort, lista)
    _, t_quick  = medir_tiempo(quick_sort,  lista)
    res_merge, t_merge = medir_tiempo(merge_sort, lista)

    print(f"\n⏱️  COMPARACIÓN DE TIEMPOS — ordenando por '{columna}'")
    print("=" * 50)
    print(f"   Bubble Sort : {t_bubble:.4f} ms")
    print(f"   Quick Sort  : {t_quick:.4f} ms")
    print(f"   Merge Sort  : {t_merge:.4f} ms")

    return {'bubble': t_bubble, 'quick': t_quick, 'merge': t_merge,
            'resultado': res_merge}

def ranking_estados(df: pd.DataFrame, columna: str,
                    ascendente: bool = True, top: int = 10) -> pd.DataFrame:
    """Devuelve el ranking de estados usando merge sort."""
    lista = list(zip(df[columna].tolist(), df['entidad'].tolist()))
    ordenada = merge_sort(lista)
    if not ascendente:
        ordenada = ordenada[::-1]

    print(f"\n🏆 RANKING por '{columna}' ({'menor → mayor' if ascendente else 'mayor → menor'})")
    print("=" * 50)
    for i, (valor, estado) in enumerate(ordenada[:top], 1):
        barra = '█' * int(valor * 2) if valor > 0 else ''
        print(f"   {i:2}. {estado:<25} {valor:.2f}  {barra}")

    return pd.DataFrame(ordenada, columns=[columna, 'entidad'])


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # 1. Comparar tiempos con grado promedio 2020
    tiempos = comparar_algoritmos(df, 'grado_2020_total')

    # 2. Comparar tiempos con % analfabetismo
    tiempos2 = comparar_algoritmos(df, 'pct_analfabeta')

    # 3. Rankings
    print("\n--- Estados con MENOR grado de escolaridad (más rezago) ---")
    ranking_estados(df, 'grado_2020_total', ascendente=True, top=10)

    print("\n--- Estados con MAYOR analfabetismo ---")
    ranking_estados(df, 'pct_analfabeta', ascendente=False, top=10)

    print("\n--- Estados con MAYOR abandono escolar 2023 ---")
    ranking_estados(df, 'abandono_sec_2023', ascendente=False, top=10)