# Bitácora de refactorización

**Nombre:** Bryan Camacho
**Matrícula:** Next-Gen Coding: Desarrollo de Software con IA Generativa (Virtual) 20261127
**Fecha:** 10/12/2026
**Rama:** `BryanPR`

Herramienta: Claude Code (app de escritorio), en una sola sesión. Validé cada
paso con `pytest` y `ruff check src`; las salidas completas están en
[`docs/evidencia/`](evidencia/).

## 0. Preparación y diagnóstico

**Línea base** ([`linea-base.txt`](evidencia/linea-base.txt)): 20 tests en
verde y **20 errores de ruff** (4 UP009, 3 SIM102, 3 SIM115, 2 C901, 2 N802,
1 SIM108, 1 N816, 1 SIM103, 1 UP015, 1 I001, 1 F401).

**Prompt de diagnóstico** (role prompting + chain-of-thought, en modo plan,
sin editar nada):

> Actúa como revisor senior de Python especializado en código legado. Lee
> README.md, pyproject.toml, todo `src/` y `tests/`. Antes de recomendar
> nada, razona paso a paso: (1) qué hace cada módulo, (2) qué *code smells*
> ves en cada uno, citando archivo y línea, (3) qué regla de ruff los
> detecta, si alguna, y (4) qué partes del código usan los tests y por tanto
> no se pueden renombrar. Al final dame una tabla priorizada: smell →
> archivo → regla → refactorización → riesgo de romper tests. No modifiques
> archivos.

**Resultado** (resumido):

| Prioridad | Smell | Dónde | Regla ruff | Refactorización |
|---|---|---|---|---|
| Alta | Función gigante que hace de todo, 4 niveles de `if` | `gestor.registrar_venta` | C901, SIM102, SIM108 | Dividir en funciones |
| Alta | Lógica de precios duplicada | `registrar_venta` / `cotizar` | — | Extraer función |
| Alta | Menú con 9 ramas `if/elif` | `main.menu` | C901 | Una función por opción |
| Media | Números mágicos (0.16, 1000, 500, 0.10, 0.05, 200, 0.02, 5) | gestor, reportes | — | Constantes |
| Media | Archivos sin `with`, `except Exception` | almacen, reportes | SIM115 | Context managers |
| Media | Nombres crípticos (`temp2`, `aux`, `x`, `hacer_cosa`) y camelCase | todos | N802, N816 | Renombrar |
| Media | Código muerto (`calcular_descuento_viejo`, `reporteViejoCSV`, bloque comentado, `MODO_DEBUG`) | gestor, reportes | F401 | Eliminar |
| Baja | Sin type hints | todos | — | Agregar |
| Baja | Ordenamiento de burbuja hecho a mano | `reportes.mas_vendidos` | — | `sorted()` |
| Baja | Estado global con `global` | gestor | — | Encapsular (riesgoso: los tests leen `gestor.INVENTARIO`) |

La IA detectó algo que yo no había visto: `test_cotizar_coincide_con_el_total_de_la_venta`
compara dos floats con `==`, así que cualquier cambio en el **orden** de las
operaciones de dinero podía romperlo aunque la fórmula fuera "la misma".

## 1. Configuración (CLAUDE.md y .claudeignore)

**Prompt** (meta-prompting: le pedí a la IA que me ayudara a escribir el
contexto en lugar de escribirlo yo a ciegas):

> Necesito un CLAUDE.md para este repositorio. Antes de escribirlo, dime qué
> información necesitaría un asistente de IA para refactorizar este proyecto
> sin romperlo y qué preguntas me harías. Luego escríbelo con: qué hace el
> proyecto, mapa de módulos, comandos de pytest y ruff, reglas obligatorias,
> convenciones de estilo y un ejemplo antes/después del estilo esperado.
> Escribe también un .claudeignore con lo que no aporte contexto.

- `CLAUDE.md` v1 (commit `f2d7620`): proyecto, módulos, comandos, 4 reglas,
  convenciones y ejemplo antes/después.
- `.claudeignore`: `.venv/`, `__pycache__/`, cachés de pytest y ruff, `.git/`
  y `docs/evidencia/` (logs, no código).
- `CLAUDE.md` v2 (commit `43b62b8`): lo cambié después del intento fallido A
  (ver sección 3). Añadí: no usar `# noqa`, cambios uno por uno, la lista de
  la API pública que usan los tests, el aviso sobre los decimales y cómo
  correr pytest/ruff desde `.venv`.

## 2. Refactorizaciones

| # | Prompt usado | Técnica | Cambio realizado | Justificación | Tests / ruff | Commit |
|---|---|---|---|---|---|---|
| T | *"Antes de tocar el cálculo de precios, escribe en un archivo nuevo `tests/test_casos_borde.py` pruebas para los límites de las reglas de negocio (500, 1000, VIP en 200, prefijo VIP en mayúsculas, ticket con/sin descuento, JSON corrupto). Córrelas contra el código ORIGINAL: deben pasar antes de refactorizar. No modifiques los tests existentes."* | 4 componentes | 6 pruebas nuevas en un archivo aparte | Los tests originales no revisaban los límites exactos; quería una red de seguridad antes de R3 y R4 | 26 passed / 20 | `ca17829` |
| 1 | *"Contexto: CLAUDE.md. Tarea: elimina el código muerto de `src/`. Antes de borrar cada cosa, razona y demuestra con una búsqueda en todo el repo (incluyendo tests) que nadie la usa. Candidatos: `calcular_descuento_viejo`, el bloque comentado `exportar_txt`, `reporteViejoCSV`, `MODO_DEBUG`, `import os` de reportes y las cabeceras `coding: utf-8`. Formato: lista de lo borrado con la evidencia de que no se usaba."* | 4 componentes + CoT | Se borraron 2 funciones, 1 bloque comentado, 1 variable, 1 import y 4 cabeceras | Código que nadie llama confunde y hay que mantenerlo. La búsqueda confirmó que solo aparecían las definiciones | 26 passed / 20 → 13 | `f9fe48a` |
| 2 | *"Reemplaza los números mágicos de gestor.py y reportes.py por constantes con nombre en MAYÚSCULAS al inicio del módulo. Ejemplos del estilo que quiero: `0.16` → `TASA_IVA = 0.16`; `if aux >= 1000` → `UMBRAL_DESCUENTO_ALTO = 1000`; `< 5` → `STOCK_MINIMO = 5`. Sigue ese patrón para el resto (500, 0.10, 0.05, 200, 0.02, "VIP"). No cambies ninguna operación, solo los literales."* | Few-shot | 8 constantes en gestor y `STOCK_MINIMO` en reportes. `cliente[0:3] == "VIP"` → `startswith(PREFIJO_VIP)` | Las reglas de negocio quedan juntas y con nombre; cambiar el IVA ya es una sola línea | 26 passed / 13 | `805764c` |
| 3 | *"registrar_venta y cotizar repiten la fórmula de descuentos e IVA. Propón 3 diseños distintos para eliminar la duplicación, evalúa cada uno según: riesgo de cambiar los redondeos (un test compara floats con ==), claridad y cuánto toca. Descarta los que no convenzan explicando por qué, y aplica solo el elegido."* | Tree-of-thought | Nuevas `descuento_por_volumen()`, `es_cliente_vip()` y `calcular_importes()`; las dos funciones las usan | Una sola fuente de verdad para el precio. Los 4 `if` anidados del VIP pasaron a una sola condición | 26 passed / 13 → 8 | `79fe62e` |
| 4 | Cadena de 3 prompts, con `pytest` entre cada uno: **(1)** *"Saca las validaciones de registrar_venta a `validar_venta()` usando cláusulas de guarda; mismos mensajes de error y mismo orden."* **(2)** *"Ahora extrae el armado del ticket a `armar_ticket(venta)`; el texto debe quedar idéntico."* **(3)** *"Por último arma el registro de la venta como diccionario literal, con las claves en el mismo orden (importa para el JSON)."* | Prompt chaining | `registrar_venta` pasó de ~75 a ~25 líneas, con 2 funciones auxiliares | Cada función hace una sola cosa. Los pasos chicos permitieron validar cada uno por separado | 26 passed en los 3 eslabones / 8 | `0c010bd` |
| 5 | *"Renombra con nombres descriptivos y snake_case. Ejemplos: `hacer_cosa` → `formatear_dinero`, `hayArchivo` → `existe_archivo`, `contadorVentas` → `contador_ventas`, `temp2` → lo que realmente contiene (`producto`, `resultados`...). Actualiza todos los usos en los 4 módulos. NO renombres agregarProducto ni buscarProducto. Convierte los comentarios que describen funciones en docstrings."* | Few-shot | Renombres en los 4 módulos; comentarios → docstrings; comprensiones de lista en `buscarProducto` y `productos_stock_bajo` | Los nombres dicen qué contiene cada cosa; estilo PEP 8 consistente | 26 passed / 8 → 6 | `f4c4382` |
| 6 | *"En almacen.py: usa `with open(...)` en todos los archivos. Antes de cambiar `except Exception`, razona qué excepciones pueden salir realmente de `json.load` dentro de ese try y captura solo esas, sin cambiar qué casos regresan False. Simplifica `existe_archivo`."* | 4 componentes + CoT | `with` en lectura y escritura; `except ValueError`; `update`/`extend` en vez de bucles | La IA razonó que `JSONDecodeError` y `UnicodeDecodeError` heredan de `ValueError`, así que el comportamiento no cambia y ya no se esconden otros errores | 26 passed / 6 → 2 | `0097fd2` |
| 7 | *"Actúa como desarrollador que mantiene apps de consola. `menu()` tiene complejidad 17. Sepárala en una función por opción y usa un diccionario de despacho. La salida en pantalla debe ser idéntica: compruébalo corriendo el menú original y el nuevo con la misma secuencia de entradas."* | Role prompting | Una función por opción + diccionario `ACCIONES`; imports ordenados | Agregar una opción ya no obliga a tocar un `if/elif` gigante | 26 passed / 2 → **0** | `d003c4e` |
| 8 | *"Agrega type hints a todas las funciones de gestor.py y almacen.py con sintaxis de Python 3.10. Ejemplo: `def cotizar(codigo, cantidad):` → `def cotizar(codigo: str, cantidad: int \| None) -> float \| None:`. Para productos y ventas define alias `Producto = dict[str, Any]`."* | Few-shot | Firmas tipadas, alias `Producto` y `Venta`, variables globales anotadas | Las firmas documentan qué entra y qué sale; el editor detecta errores antes | 26 passed / 0 | `0772e20` |

Detalles que revisé yo y no solo la IA:

- **R4, eslabón 2:** el ticket antes decidía si mostrar el descuento con el
  valor sin redondear (`desc > 0`), y ahora usa el redondeado
  (`venta["descuento"] > 0`). Pueden diferir si el descuento queda entre 0 y
  0.005. Revisé las reglas: el descuento más chico posible es el VIP sobre más
  de $200 (≥ $4.02), así que nunca pasa. Lo acepté.
- **R7:** comparé la salida del menú original (rama `main`) con la nueva,
  usando la misma secuencia de 24 entradas (alta, venta VIP, error, cotización
  con un dato inválido, reportes, opción inválida y salir). El `diff` salió
  vacío: 125 líneas idénticas
  ([`R7-menu.txt`](evidencia/R7-menu.txt)).

## 3. Refactorizaciones que intenté pero no funcionaron

### Intento A — Prompt vago, sin CLAUDE.md

**Prompt** (literal, antes de crear el CLAUDE.md, en una copia aparte del
proyecto):

> refactoriza src/gestor.py para que quede limpio

**Qué pasó** ([`intento-A-prompt-vago.txt`](evidencia/intento-A-prompt-vago.txt)):

- Esperaba que rompiera los tests, pero **no los rompió**: los 26 pasaron. La
  IA fue cuidadosa y respetó `agregarProducto` y `buscarProducto`.
- Lo que falló fue el proceso:
  - Hizo unas 8 refactorizaciones distintas en un solo cambio de **317 líneas**
    (extraer funciones, constantes, renombres, borrar código muerto...). Así
    es imposible revisarlas una por una o hacer un commit por cada una.
  - No encontró `pytest` ni `ruff` (estaban en el `.venv`) y **no corrió el
    linter**: probó con un script propio y revisó el estilo "a mano".
  - Para que `contadorVentas` no marcara error, le puso `# noqa: N816`. O sea,
    **silenció al linter** en vez de corregir el nombre, porque yo le había
    dicho que solo tocara gestor.py.

**Por qué lo descarté:** el resultado se veía bien, pero no lo podía revisar
ni defender paso a paso, y escondía un problema con `noqa`.

**Qué cambié:** escribí la v2 del CLAUDE.md con reglas para esto (no `noqa`,
un cambio a la vez, cómo correr las herramientas desde `.venv`, lista de la
API pública). Con prompts de 4 componentes, las mismas mejoras salieron en
R1–R5 en pasos chicos y validados.

### Intento B — Encapsular el estado global en una clase `Tienda`

**Prompt** (literal, sobre una copia del código ya en R8, con el CLAUDE.md v2):

> Contexto: eres un desarrollador senior de Python. En src/gestor.py el estado
> vive en variables globales de módulo (INVENTARIO, VENTAS, contador_ventas,
> ultimo_error) que se modifican con `global` desde muchas funciones, y
> almacen.py las modifica desde fuera.
> Instrucción: encapsula ese estado en una clase `Tienda` con atributos de
> instancia y métodos para las operaciones; crea una instancia única a nivel
> de módulo y haz que las funciones públicas actuales deleguen en ella.
> Ajusta almacen.py y reportes.py para usar la instancia. No modifiques
> tests/ ni pyproject.toml.
> Formato esperado: aplica el cambio, corre pytest y ruff, y responde con el
> diseño, la salida real y las concesiones que tuviste que hacer para que
> pasaran los tests.

**Qué pasó** ([`intento-B-clase-tienda.txt`](evidencia/intento-B-clase-tienda.txt)):

- Otra vez me equivoqué en la predicción: pensé que rompería los tests porque
  leen `gestor.INVENTARIO` y `gestor.ultimo_error` directamente, pero **pasaron
  los 26 y ruff quedó limpio**.
- Para lograrlo, la IA usó un truco: un `__getattr__` **a nivel de módulo**
  que redirige `gestor.INVENTARIO`, `gestor.ultimo_error`, etc. a la instancia
  `tienda`. Ella misma avisó que esos nombres quedan como "solo lectura".
- Lo comprobé: si algún código hace `gestor.ultimo_error = "..."` (justo lo
  que hacía `almacen.py` antes), Python crea una variable nueva en el módulo
  que **tapa** a la de la instancia sin avisar. Desde ahí, `main.py` mostraría
  un mensaje de error viejo:

  ```
  tienda.ultimo_error = 'codigo vacio'
  gestor.ultimo_error = 'mensaje viejo'  <- lo que lee main.py
  ```

  Ningún test detecta este caso.
- Además el cambio tocó unas **720 líneas** en 3 archivos y duplicó cada
  función pública como envoltorio del método.

**Por qué lo descarté:** pasar los tests no significa que el cambio sea
seguro. Mientras los tests (que no puedo modificar) lean el estado como
variable de módulo, encapsularlo exige un truco que vuelve el código más
difícil de entender y deja una trampa silenciosa. El costo es mayor que el
beneficio. Lo dejo como mejora para cuando la API pública se pueda cambiar.

**Qué aprendí:** "los tests pasan" es una condición necesaria, no
suficiente. Hay que pedirle a la IA que explique sus concesiones (eso lo
pedí en el formato de salida y fue lo que me permitió encontrar el problema).

## 4. Lo que dejé pendiente a propósito

- `reportes.mas_vendidos` sigue usando ordenamiento de burbuja (le cambié los
  nombres, pero no el algoritmo). `sorted(..., key=..., reverse=True)` es
  estable y daría el mismo orden en empates, pero lo dejé para otro PR.
- Los reportes siguen armando el texto con `s = s + ...` en lugar de f-strings
  o `"\n".join(...)`.
- `reportes.py` y `main.py` todavía no tienen type hints.
- `ultimo_error` sigue siendo global (ver intento B).

## 5. Resultado final

| Métrica | Inicio | Final |
|---|---|---|
| Tests | 20 passed | 26 passed (20 originales + 6 nuevos) |
| Errores de ruff | 20 | **0** |
| Líneas de `registrar_venta` | ~75 | ~25 |
| Complejidad de `menu()` | 17 | < 10 |
| Funciones muertas | 2 + 1 comentada | 0 |
