import pandas as pd
import re
import time

# modulo de busqueda - implementamos 4 metodos distintos
# secuencial, binaria, regex y hash table

# 3.1 busqueda secuencial
def busqueda_secuencial(df, columna, valor):
    # recorre todo el dataframe fila por fila, O(n)
    encontrados = []
    for i, fila in df.iterrows():
        if fila[columna] == valor:
            encontrados.append(fila)
    return encontrados


# 3.2 busqueda binaria
def busqueda_binaria(lista_ordenada, objetivo, tolerancia=0.1):
    # requiere que la lista ya este ordenada, O(log n)
    # busca estados con un valor cercano al objetivo dentro de la tolerancia
    encontrados = []
    izq, der = 0, len(lista_ordenada) - 1

    while izq <= der:
        mid = (izq + der) // 2
        val_mid = lista_ordenada[mid][0]

        if abs(val_mid - objetivo) <= tolerancia:
            encontrados.append(lista_ordenada[mid])
            # expandimos hacia la izquierda por si hay mas dentro del rango
            k = mid - 1
            while k >= 0 and abs(lista_ordenada[k][0] - objetivo) <= tolerancia:
                encontrados.append(lista_ordenada[k])
                k -= 1
            # expandimos hacia la derecha
            k = mid + 1
            while k < len(lista_ordenada) and abs(lista_ordenada[k][0] - objetivo) <= tolerancia:
                encontrados.append(lista_ordenada[k])
                k += 1
            break
        elif val_mid < objetivo:
            izq = mid + 1
        else:
            der = mid - 1

    return encontrados


# 3.3 busqueda por expresiones regulares
def busqueda_patron(df, columna, patron):
    # filtra filas cuyo valor en 'columna' coincide con el patron regex
    mascara = df[columna].astype(str).str.contains(patron, flags=re.IGNORECASE, na=False)
    return df[mascara]


# 3.5 hash table implementada a mano
class HashTableEstados:
    # usamos encadenamiento para manejar colisiones
    def __init__(self, capacidad=64):
        self.capacidad = capacidad
        self.tabla = [[] for _ in range(capacidad)]
        self.total = 0

    def _hash(self, clave):
        # sumamos los valores ascii de cada caracter
        return sum(ord(c) for c in clave.lower()) % self.capacidad

    def insertar(self, clave, valor):
        idx = self._hash(clave)
        for par in self.tabla[idx]:
            if par[0] == clave:
                par[1].update(valor)
                return
        self.tabla[idx].append([clave, valor])
        self.total += 1

    def buscar(self, clave):
        # acceso directo O(1)
        idx = self._hash(clave)
        for par in self.tabla[idx]:
            if par[0].lower() == clave.lower():
                return par[1]
        return None

    def cargar_desde_df(self, df):
        for _, fila in df.iterrows():
            self.insertar(fila['entidad'], fila.to_dict())
        print(f"hash table lista: {self.total} estados cargados")


def comparar_busquedas(df, estado_objetivo):
    # corremos cada metodo 1000 veces para que el tiempo sea mas representativo
    ht = HashTableEstados()
    ht.cargar_desde_df(df)

    t0 = time.perf_counter()
    for _ in range(1000):
        busqueda_secuencial(df, 'entidad', estado_objetivo)
    t_sec = (time.perf_counter() - t0) / 1000 * 1000

    t0 = time.perf_counter()
    for _ in range(1000):
        ht.buscar(estado_objetivo)
    t_hash = (time.perf_counter() - t0) / 1000 * 1000

    print(f"\ncomparacion de tiempos para '{estado_objetivo}':")
    print("-" * 40)
    print(f"  secuencial : {t_sec:.4f} ms")
    print(f"  hash table : {t_hash:.4f} ms")
    print(f"  la hash table es {t_sec/t_hash:.1f}x mas rapida")


if __name__ == "__main__":
    df = pd.read_csv("data/clean/rezago_limpio.csv")

    # la busqueda binaria necesita la lista ordenada de antemano
    lista_ord = sorted(zip(df['grado_2020_total'], df['entidad']))

    print("=" * 50)
    print("modulo de busqueda - rezago educativo")
    print("=" * 50)

    # 3.1 secuencial
    print("\nbusqueda secuencial - Chiapas:")
    res = busqueda_secuencial(df, 'entidad', 'Chiapas')
    for r in res:
        print(f"  grado 2020: {r['grado_2020_total']} | analfabetismo: {r['pct_analfabeta']}%")

    # 3.2 binaria
    print("\nbusqueda binaria - estados con grado ~9.5 (+-0.2):")
    res_bin = busqueda_binaria(lista_ord, objetivo=9.5, tolerancia=0.2)
    for valor, estado in sorted(res_bin):
        print(f"  {estado:<30} grado: {valor}")

    # 3.3 regex
    print("\nregex - estados con 'San' o 'Baja':")
    res_re = busqueda_patron(df, 'entidad', r'San|Baja')
    for _, fila in res_re.iterrows():
        print(f"  {fila['entidad']}")

    print("\nregex - estados que terminan en 'a':")
    res_re2 = busqueda_patron(df, 'entidad', r'a$')
    for _, fila in res_re2.iterrows():
        print(f"  {fila['entidad']}")

    # 3.5 hash table
    print("\nhash table - busqueda directa:")
    ht = HashTableEstados()
    ht.cargar_desde_df(df)
    for estado in ['Oaxaca', 'Nuevo León', 'Chiapas']:
        datos = ht.buscar(estado)
        if datos:
            print(f"  {estado}: grado={datos['grado_2020_total']} | analfabetismo={datos['pct_analfabeta']}%")

    # comparacion final de tiempos
    comparar_busquedas(df, 'Oaxaca') 