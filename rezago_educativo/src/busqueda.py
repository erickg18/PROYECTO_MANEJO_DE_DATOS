import pandas as pd
import re
import time

# ─── 3.1 Búsqueda Secuencial ──────────────────────────────

def busqueda_secuencial(df: pd.DataFrame, columna: str, valor) -> list:
    """O(n) — Recorre todos los registros uno por uno."""
    resultados = []
    for i, fila in df.iterrows():
        if fila[columna] == valor:
            resultados.append(fila)
    return resultados

# ─── 3.2 Búsqueda Binaria ─────────────────────────────────

def busqueda_binaria(lista_ordenada: list, objetivo: float,
                     tolerancia: float = 0.1) -> list:
    """
    O(log n) — Solo funciona sobre lista ordenada.
    Busca estados con valor cercano al objetivo (±tolerancia).
    """
    resultados = []
    izq, der = 0, len(lista_ordenada) - 1

    while izq <= der:
        mid = (izq + der) // 2
        valor_mid = lista_ordenada[mid][0]

        if abs(valor_mid - objetivo) <= tolerancia:
            # Encontró uno — expandir hacia ambos lados
            resultados.append(lista_ordenada[mid])
            # Buscar a la izquierda
            k = mid - 1
            while k >= 0 and abs(lista_ordenada[k][0] - objetivo) <= tolerancia:
                resultados.append(lista_ordenada[k]); k -= 1
            # Buscar a la derecha
            k = mid + 1
            while k < len(lista_ordenada) and abs(lista_ordenada[k][0] - objetivo) <= tolerancia:
                resultados.append(lista_ordenada[k]); k += 1
            break
        elif valor_mid < objetivo:
            izq = mid + 1
        else:
            der = mid - 1

    return resultados

# ─── 3.3 Búsqueda por Patrón (Expresiones Regulares) ──────

def busqueda_patron(df: pd.DataFrame, columna: str, patron: str) -> pd.DataFrame:
    """O(n) — Busca estados cuyo nombre coincide con un patrón regex."""
    mascara = df[columna].astype(str).str.contains(patron, flags=re.IGNORECASE, na=False)
    return df[mascara]

# ─── 3.5 Hash Table ───────────────────────────────────────

class HashTableEstados:
    """
    Tabla de dispersión para acceso O(1) por nombre de estado.
    Implementada manualmente con manejo de colisiones por encadenamiento.
    """
    def __init__(self, capacidad: int = 64):
        self.capacidad = capacidad
        self.tabla = [[] for _ in range(capacidad)]
        self.total = 0

    def _hash(self, clave: str) -> int:
        return sum(ord(c) for c in clave.lower()) % self.capacidad

    def insertar(self, clave: str, valor: dict):
        idx = self._hash(clave)
        for par in self.tabla[idx]:
            if par[0] == clave:
                par[1].update(valor)
                return
        self.tabla[idx].append([clave, valor])
        self.total += 1

    def buscar(self, clave: str) -> dict:
        idx = self._hash(clave)
        for par in self.tabla[idx]:
            if par[0].lower() == clave.lower():
                return par[1]
        return None

    def cargar_desde_df(self, df: pd.DataFrame):
        for _, fila in df.iterrows():
            self.insertar(fila['entidad'], fila.to_dict())
        print(f"✓ Hash table cargada: {self.total} estados")

# ─── Comparación de tiempos ───────────────────────────────

def comparar_busquedas(df: pd.DataFrame, estado_objetivo: str):
    """Compara tiempo de búsqueda secuencial vs hash table."""

    # Preparar hash table
    ht = HashTableEstados()
    ht.cargar_desde_df(df)

    # Búsqueda secuencial
    t0 = time.perf_counter()
    for _ in range(1000):
        busqueda_secuencial(df, 'entidad', estado_objetivo)
    t_sec = (time.perf_counter() - t0) / 1000 * 1000

    # Búsqueda hash
    t0 = time.perf_counter()
    for _ in range(1000):
        ht.buscar(estado_objetivo)
    t_hash = (time.perf_counter() - t0) / 1000 * 1000

    print(f"\n⚡ COMPARACIÓN DE BÚSQUEDA — '{estado_objetivo}'")
    print("=" * 50)
    print(f"   Secuencial : {t_sec:.4f} ms")
    print(f"   Hash Table : {t_hash:.4f} ms")
    print(f"   Hash es {t_sec/t_hash:.1f}x más rápido")


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # Lista ordenada para búsqueda binaria
    lista_ord = sorted(zip(df['grado_2020_total'], df['entidad']))

    print("=" * 50)
    print("   MÓDULO DE BÚSQUEDA — Rezago Educativo")
    print("=" * 50)

    # 1. Búsqueda secuencial
    print("\n🔍 [3.1] Búsqueda Secuencial — Chiapas:")
    res = busqueda_secuencial(df, 'entidad', 'Chiapas')
    for r in res:
        print(f"   Grado promedio 2020: {r['grado_2020_total']} | Analfabetismo: {r['pct_analfabeta']}%")

    # 2. Búsqueda binaria
    print("\n🔍 [3.2] Búsqueda Binaria — estados con grado ~9.5 (±0.2):")
    res_bin = busqueda_binaria(lista_ord, objetivo=9.5, tolerancia=0.2)
    for valor, estado in sorted(res_bin):
        print(f"   {estado:<30} grado: {valor}")

    # 3. Expresiones regulares
    print("\n🔍 [3.3] Búsqueda por patrón regex — estados con 'San' o 'Baja':")
    res_re = busqueda_patron(df, 'entidad', r'San|Baja')
    for _, fila in res_re.iterrows():
        print(f"   {fila['entidad']}")

    print("\n🔍 [3.3] Búsqueda por patrón regex — estados que terminan en 'a':")
    res_re2 = busqueda_patron(df, 'entidad', r'a$')
    for _, fila in res_re2.iterrows():
        print(f"   {fila['entidad']}")

    # 4. Hash table
    print("\n🔍 [3.5] Hash Table — búsqueda directa:")
    ht = HashTableEstados()
    ht.cargar_desde_df(df)
    for estado in ['Oaxaca', 'Nuevo León', 'Chiapas']:
        datos = ht.buscar(estado)
        if datos:
            print(f"   {estado}: grado={datos['grado_2020_total']} | analfabetismo={datos['pct_analfabeta']}%")

    # 5. Comparación de tiempos
    comparar_busquedas(df, 'Oaxaca')