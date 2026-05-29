# 📚 Análisis de Rezago Educativo en México
Datos: INEGI / SEP — 32 entidades federativas  

---

## 📋 Descripción general

Este proyecto analiza el rezago educativo en México a nivel estatal usando datos reales del INEGI y la SEP. Se implementaron desde cero algoritmos de clasificación, ordenamiento y búsqueda sobre un dataset construido a partir de tres fuentes oficiales, y los resultados se almacenaron en una base de datos relacional SQLite con visualizaciones generadas con matplotlib y seaborn.

---

## 🗂️ Estructura del proyecto

```
rezago_educativo/
│
├── data/
│   ├── raw/                    ← Archivos originales del INEGI (.xlsx)
│   │   ├── alfabetismo.xlsx
│   │   ├── grado_promedio.xlsx
│   │   └── abandono.xlsx
│   └── clean/
│       └── rezago_limpio.csv   ← Dataset maestro procesado
│
├── src/
│   ├── limpieza.py             ← Carga y limpieza de los 3 datasets
│   ├── clasificacion.py        ← Clasificación de variables y estados (Unidad 1)
│   ├── ordenamiento.py         ← Bubble, Quick y Merge Sort (Unidad 2)
│   ├── busqueda.py             ← Búsqueda secuencial, binaria, regex y hash (Unidad 3)
│   ├── database.py             ← Base de datos SQLite y consultas SQL (Unidad 5)
│   └── diccionario_datos.py    ← Diccionario de datos del proyecto
│
├── visualizaciones/
│   └── graficas.py             ← Generación de las 6 gráficas finales
│
├── output/                     ← Gráficas generadas (.png) y diccionario (.csv)
├── main.py                     ← Punto de entrada: ejecuta todo el proyecto
└── README.md                   ← Este archivo
```

---

## 📦 Instalación

### 1. Clona o descarga el repositorio

```bash
git clone <url-del-repo>
cd rezago_educativo
```

### 2. Instala las dependencias

```bash
pip install pandas openpyxl matplotlib seaborn plotly
```

### 3. Coloca los archivos fuente

Descarga los datasets del INEGI y colócalos en `data/raw/` con estos nombres exactos:

| Archivo | Fuente |
|---|---|
| `alfabetismo.xlsx` | INEGI — Población de 15+ según condición de alfabetismo, 2020 |
| `grado_promedio.xlsx` | INEGI — Grado promedio de escolaridad por entidad y sexo, 2010-2020 |
| `abandono.xlsx` | SEP vía INEGI — Tasa de abandono escolar en secundaria, 2000-2023 |

### 4. Ejecuta el proyecto

```bash
python main.py
```

---

## 🔬 Descripción de cada módulo

### `src/limpieza.py` — Fuentes de información (Unidad 1.1 y 1.2)

Lee los tres archivos `.xlsx` del INEGI, que tienen encabezados institucionales en las primeras filas y notas al pie al final. Cada función:

- Salta las filas de encabezado con `skiprows`
- Elimina filas vacías y notas al pie detectando texto no numérico
- Renombra las columnas a nombres estándar en minúsculas
- Calcula el porcentaje de analfabetismo a partir de los valores absolutos
- Une los tres datasets en uno solo por nombre de entidad federativa

El resultado es `data/clean/rezago_limpio.csv` con **32 entidades y 18 columnas**.

---

### `src/clasificacion.py` — Clasificación de información (Unidad 1)

Implementa dos funciones principales:

**`clasificar_columnas(df)`** — Recorre todas las columnas del dataset y las separa en tres categorías según su tipo de dato:
- Categóricas (`object`): nombre de entidad, nivel de rezago
- Numéricas continuas (`float64`): grados promedio, porcentajes, tasas
- Numéricas discretas (`int64`): población total

**`clasificar_entidades_por_rezago(df)`** — Aplica una función de clasificación sobre el grado promedio 2020 de cada estado:
- **Alto**: grado < 8.5 → no completó secundaria
- **Medio**: grado entre 8.5 y 9.5
- **Bajo**: grado > 9.5

Resultado: 3 estados con rezago Alto (Chiapas, Guerrero, Oaxaca), 6 Medio, 23 Bajo.

---

### `src/ordenamiento.py` — Algoritmos de ordenamiento (Unidad 2)

Implementa tres algoritmos **desde cero** (sin usar `sort()` de Python) sobre listas de tuplas `(valor, nombre_estado)`:

| Algoritmo | Complejidad | Descripción |
|---|---|---|
| `bubble_sort` | O(n²) | Compara pares adyacentes y los intercambia |
| `quick_sort` | O(n log n) promedio | Divide por pivote central recursivamente |
| `merge_sort` | O(n log n) | Divide a la mitad, ordena y fusiona |

La función `comparar_algoritmos()` mide el tiempo de ejecución de los tres sobre el mismo dataset y los muestra comparativamente. La función `ranking_estados()` usa merge sort para generar rankings visuales con barras ASCII.

---

### `src/busqueda.py` — Algoritmos de búsqueda (Unidad 3)

Implementa cuatro métodos de búsqueda cubriendo los subtemas 3.1, 3.2, 3.3 y 3.5:

**`busqueda_secuencial`** (3.1) — Recorre fila por fila el DataFrame hasta encontrar el valor exacto. Complejidad O(n).

**`busqueda_binaria`** (3.2) — Opera sobre una lista previamente ordenada. Usa el algoritmo clásico de división por mitades para encontrar estados con un valor cercano al objetivo (dentro de una tolerancia). Complejidad O(log n).

**`busqueda_patron`** (3.3) — Usa expresiones regulares (`re`) para filtrar estados por nombre. Por ejemplo: buscar todos los estados que contengan "San" o "Baja", o que terminen en "a".

**`HashTableEstados`** (3.5) — Implementación manual de tabla de dispersión con:
- Función hash basada en la suma de valores ASCII del nombre
- Manejo de colisiones por encadenamiento (listas en cada bucket)
- Capacidad configurable (default: 64 buckets)
- Acceso O(1) por nombre de estado

Comparación de tiempos sobre 1,000 búsquedas: la Hash Table resultó **1,281 veces más rápida** que la búsqueda secuencial.

---

### `src/database.py` — Base de datos relacional (Unidad 5)

Crea una base de datos SQLite (`data/rezago_educativo.db`) con 4 tablas relacionadas:

```
estados ──────────────┬── indicadores_2020
    │                 ├── historico_grado
    │                 └── historico_abandono
    └── (PK: entidad)
```

Las tablas `historico_grado` e `historico_abandono` están en formato largo (*long format*), lo que permite consultas temporales eficientes con `GROUP BY anio`.

Se incluyen 5 consultas SQL de ejemplo:
1. Conteo de estados por nivel de rezago
2. Top 5 estados con mayor analfabetismo
3. Evolución del grado promedio nacional 2010–2020
4. Brecha de género por estado en 2020
5. Estados con mayor mejora en abandono escolar 2000→2023

---

### `visualizaciones/graficas.py` — Visualizaciones

Genera 6 gráficas guardadas en `output/`:

| Archivo | Descripción |
|---|---|
| `1_ranking_grado.png` | Ranking horizontal de todos los estados por grado promedio 2020, coloreado por nivel de rezago |
| `2_dispersion.png` | Dispersión escolaridad vs analfabetismo, con estados etiquetados |
| `3_evolucion.png` | Evolución del grado promedio 2010–2020 para 5 estados destacados vs promedio nacional |
| `4_brecha_genero.png` | Gráfica de barras agrupadas comparando grado promedio hombres vs mujeres por estado |
| `5_abandono.png` | Evolución de la tasa de abandono escolar en secundaria 2000–2023 |
| `6_algoritmos.png` | Curvas de tiempo de los 3 algoritmos de ordenamiento para distintos tamaños de dataset |

---

### `src/diccionario_datos.py` — Diccionario de datos

Documenta cada variable del proyecto: nombre, tipo de dato, descripción y rango de valores observados. Se puede imprimir en consola o exportar a `output/diccionario_datos.csv`.

---

## 📊 Principales hallazgos

1. **Chiapas, Guerrero y Oaxaca** concentran los peores indicadores en los tres ejes: grado de escolaridad, analfabetismo y abandono escolar.
2. **La brecha de género** persiste en todos los estados. Chiapas tiene la mayor diferencia: los hombres promedian 0.59 grados más que las mujeres.
3. **El grado promedio nacional** subió de 8.60 en 2010 a 9.72 en 2020, un avance de más de un grado en 10 años.
4. **Yucatán** registró la mayor reducción en abandono escolar: de 8.4% en 2000 a -0.6% en 2020.
5. **La Hash Table es 1,281x más rápida** que la búsqueda secuencial, demostrando en datos reales la importancia de elegir la estructura de datos correcta.

---

## 🗃️ Diccionario de datos resumido

| Variable | Tabla | Tipo | Descripción |
|---|---|---|---|
| `entidad` | todas | Texto | Nombre oficial de la entidad federativa |
| `nivel_rezago` | estados | Texto | Alto / Medio / Bajo según grado promedio 2020 |
| `total_pob` | indicadores_2020 | Entero | Población de 15 años y más |
| `pct_analfabeta` | indicadores_2020 | Decimal | % de población analfabeta |
| `grado_promedio` | indicadores_2020 | Decimal | Grado promedio de escolaridad 2020 |
| `anio` | historico_grado | Entero | Año censal: 2010, 2015 o 2020 |
| `sexo` | historico_grado | Texto | Total / Hombres / Mujeres |
| `grado` | historico_grado | Decimal | Grado promedio de escolaridad |
| `tasa` | historico_abandono | Decimal | Tasa de abandono escolar en secundaria (%) |

---

## 📚 Fuentes

- INEGI. *Censo de Población y Vivienda 2020*. https://www.inegi.org.mx
- INEGI. *Encuesta Intercensal 2015*. https://www.inegi.org.mx
- SEP. *Estadística e indicadores educativos 2000–2023*. https://www.planeacion.sep.gob.mx
