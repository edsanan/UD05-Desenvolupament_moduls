# 06. Gestión Avanzada de Almacén: Unidades de Medida y Trazabilidad

## 1. Fundamentos de la Gestión Avanzada en Odoo 18

### 1.1. Superando la Gestión Básica de Stock

En los modelos iniciales de catálogo e inventario, los productos suelen gestionarse bajo dos suposiciones simplificadas:

- Que cada unidad física es fungible e indistinguible de cualquier otra unidad del mismo artículo.

- Que el artículo se compra, se almacena y se vende utilizando siempre la misma magnitud física (habitualmente unidades sueltas).

En la actividad empresarial real, estas suposiciones son insuficientes. Determinados sectores exigen:

- **Trazabilidad unitaria estricta:** Conocer el historial completo de procedencia, almacenamiento y destino de cada ejemplar individual (garantías técnicas, números de bastidor, números de serie).

- **Control por lotes y caducidades:** Agrupar existencias homogéneas fabricadas o recibidas conjuntamente (componentes químicos, productos con fecha de vencimiento o retiradas de producto por seguridad).

- **Flexibilidad volumétrica y dimensional:** Comprar material a proveedores en embalajes mayoristas (palés, cajas, bobinas de metraje) mientras que el almacén gestiona existencias en metros o unidades y se despacha al cliente final en fracciones comerciales distintas.

Odoo 18 resuelve estas casuísticas mediante dos subsistemas integrados: el motor de **Unidades de Medida (UdM)** y el sistema de **Trazabilidad por Lotes y Series**.![Esquema conceptual: Conversión de Unidades de Medida y Trazabilidad en Odoo](assets/images/53_almacen_avanzado_resumen.png "Figura 53: Conversión de embalajes a unidades base y seguimiento unitario mediante lotes y series")

## 2. Unidades de Medida (UdM): Arquitectura y Modelos

El módulo de inventario de Odoo permite disociar la unidad en la que se registra el inventario interno de la unidad en la que se tramitan las compras o las ventas.

### 2.1. Habilitación en los Ajustes del Sistema

Para desbloquear esta funcionalidad:

1. Navega a **Ajustes → Ventas → Catálogo de productos** (o **Ajustes → Inventario → Operaciones**).

2. Localiza la opción **Unidades de medida** (*Units of Measure*) y marca la casilla correspondiente.

3. Haz clic en **Guardar**.![Activación de Unidades de Medida en Ajustes](assets/images/54_ajustes_unidades_medida.png "Figura 54: Activación de la casilla Unidades de medida en Ajustes")

### 2.2. Modelo de Datos: Categorías (`uom.category`) y Unidades (`uom.uom`)

Para garantizar la coherencia matemática y dimensional, Odoo estructura las unidades en dos niveles relacionales:

- **`uom.category` (Categorías de UdM):** Agrupa magnitudes físicas que comparten la misma dimensión dimensional (por ejemplo, *Unidad*, *Peso*, *Longitud / Distancia*, *Volumen* o *Tiempo*).

- **`uom.uom` (Unidades de medida concretas):** Registros individuales que pertenecen a una única categoría y guardan un factor matemático estricto respecto a una unidad central.

> **Regla de conversión dimensional:** Odoo únicamente permite realizar conversiones automáticas de cantidades y precios entre unidades que pertenezcan a la **misma categoría**. No es posible convertir directamente unidades de peso (kg) a unidades de volumen (litros) sin pasar por formulaciones específicas de fabricación.![Formulario de Categoría de UdM y ratios de conversión](assets/images/55_uom_configuracion_categoria.png "Figura 55: Categoría Longitud / Distancia mostrando la unidad de referencia y unidades con ratio mayor o menor")

### 2.3. Tipos de Unidad y Ratios de Conversión

Dentro de cada categoría (`uom.category`) existe obligatoriamente **una única unidad base de referencia** (*Reference Unit of Measure for this category*), cuyo ratio relativo es exactamente igual a 1,00.

El resto de unidades de esa categoría se parametrizan respecto a dicha unidad base mediante tres modalidades:

- **Unidad de referencia de esta categoría:** Punto de anclaje de la magnitud física (ejemplo: `Unidades` en la categoría *Unidad*, o `m` en la categoría *Longitud*).

- **Mayor que la unidad de medida de referencia:** El campo **Ratio** (*Ratio*) define cuántas unidades de referencia caben en esta unidad superior.

  - Ejemplo: En la categoría *Longitud*, un `Rollo de 50m` tiene tipo *Mayor que la unidad de referencia* y un ratio de `50,00`.

  - Ejemplo: En la categoría *Unidad*, una `Docena` tiene tipo *Mayor que la unidad de referencia* y un ratio de `12,00`.

- **Menor que la unidad de medida de referencia:** El campo **Ratio** define cuántas veces esta subunidad está contenida en la unidad base.

  - Ejemplo: En la categoría *Longitud*, el `Milímetro (mm)` tiene tipo *Menor que la unidad de referencia* y un ratio de `1000,00` (1 metro = 1000 mm).

```text
Estructura de conversión:

Categoría: Longitud / Distancia
|-- Metro (m)          --> Unidad de referencia (Ratio = 1.00)
|-- Bobina 50m         --> Mayor que referencia (Ratio = 50.00)   [1 Bobina = 50 m]
\-- Centímetro (cm)    --> Menor que referencia (Ratio = 100.00)  [1 m = 100 cm]
```

## 3. Operativa Comercial con Diferentes Unidades de Medida

En Odoo 18, la interfaz de la ficha de producto ubica cada unidad de medida en el contexto operativo exacto donde se aplica.

### 3.1. Asignación de UdM en la Interfaz de Odoo 18

Al abrir cualquier producto tras activar las Unidades de Medida, encontramos la configuración distribuida en dos pestañas:

1. **Pestaña Información general (Unidad de venta e inventario base):**

   - En la columna derecha, junto a los campos **Precio de venta** y **Coste**, Odoo 18 incorpora el selector contextual **por [Unidades]**.

   - Al hacer clic sobre el texto de la unidad, se despliega el menú de selección de la unidad de medida (`uom_id`).

   - Esta unidad es la referencia con la que el almacén gestiona los movimientos, el stock real a mano y la valoración monetaria del coste de inventario.![Ubicación de la Unidad de Medida base en Información General](assets/images/56a_producto_uom_general.png "Figura 56a: Selectores de UdM contextuales junto a Precio de venta y Coste en la pestaña Información general")

2. **Pestaña Compra (Unidad de aprovisionamiento con proveedores):**

   - En la pestaña **Compra**, dentro de la sección inferior **Facturas de proveedores**, se encuentra el campo específico **Unidad de medida de compra** (`uom_po_id`).

   - Aquí se establece la unidad con la que el producto se adquiere habitualmente a los distribuidores o fabricantes (por ejemplo, cajas, bobinas o paquetes).![Ubicación de la Unidad de Medida de Compra](assets/images/56b_producto_uom_compra.png "Figura 56b: Campo Unidad de medida de compra dentro de la sección Facturas de proveedores")

> **Restricción relacional obligatoria:** La unidad seleccionada en *Información general* (`uom_id`) y la seleccionada en *Compra* (`uom_po_id`) deben pertenecer forzosamente a la **misma categoría de UdM** (por ejemplo, ambas de tipo *Longitud* o ambas de tipo *Unidad*).

### 3.2. Compras en Embalaje Mayorista y Entrada Fraccionada en Almacén

Cuando emitimos una orden de compra:

1. En **Compras → Pedidos → Solicitudes de presupuesto**, añadimos el producto indicando la cantidad en su unidad de compra (por ejemplo, `2 Bobinas de 50m`).

2. El precio unitario acordado con el proveedor corresponde al precio completo de cada bobina (ejemplo: `60,00 € por bobina`).

3. Al confirmar el pedido, Odoo genera el albarán de recepción (`WH/IN`).

4. **Comportamiento en inventario:** El albarán traduce automáticamente las 2 bobinas a la unidad de medida base del almacén, mostrando una demanda de `100 Metros`.

5. Tras validar la recepción, el stock a mano se incrementa en `100,00 Metros`, registrando un coste unitario medio de 1,20 € por metro (resultado de dividir 120,00 € entre 100 metros).

### 3.3. Venta Fraccionada en Presupuestos

En el ciclo comercial de venta:

- Los comerciales pueden introducir líneas demandando metros individuales, fracciones o paquetes completos de bobina.

- Odoo recalcula de forma transparente el precio proporcional y comprueba la disponibilidad de stock consultando el saldo consolidado en metros del almacén.

## 4. Trazabilidad de Existencias: Números de Serie y Lotes

La trazabilidad permite realizar un seguimiento cronológico y geográfico de los artículos a lo largo de toda su vida operativa en la empresa.

### 4.1. Habilitación del Subsistema de Trazabilidad

Acceso: **Ajustes → Inventario → Trazabilidad**.

- Marca la casilla **Lotes y números de serie** (*Lots & Serial Numbers*).

- Opcionalmente, para productos perecederos o con garantía limitada, puede activarse **Fechas de caducidad** (*Expiration Dates*).

- Haz clic en **Guardar**.![Activación de Lotes y Números de Serie en Ajustes](assets/images/57_ajustes_inventario_trazabilidad.png "Figura 57: Ajustes de inventario con la casilla de Lotes y números de serie activada")

### 4.2. Criterios de Selección: Por Lote vs. Por Número de Serie Único

En **Odoo 18**, la trazabilidad se configura directamente desde la pestaña **Información general**:

1. Asegúrate de que el producto sea de tipo **Bienes**.
2. Marca la casilla **Rastrear inventario**.
3. Al marcarla, se despliega a su derecha el selector con las tres modalidades de seguimiento:
   - **Por cantidad:** Modo estándar (sin seguimiento individualizado). Odoo gestiona el saldo numérico global de existencias.
   - **Por lotes:** Agrupa varias unidades bajo un mismo identificador de lote (adecuado para productos fabricados en tandas, como botes de lubricante o consumibles).
   - **Por número de serie único:** Exige que cada unidad física cuente con un código individual irrepetible (adecuado para bicicletas completas, cuadros o componentes de alto valor).![Configuración del seguimiento en Odoo 18](assets/images/58_producto_selector_trazabilidad.png "Selector de seguimiento integrado junto a Rastrear inventario en Odoo 18")

### 4.3. El Modelo Relacional `stock.lot`

Tanto los lotes como los números de serie se almacenan en el mismo modelo de datos: **`stock.lot`**.

Cada registro de este modelo contiene:

- `name`: Código alfanumérico identificativo del lote o número de serie.

- `product_id`: Producto al que pertenece de forma exclusiva.

- `company_id`: Empresa propietaria.

- Enlaces con las líneas de movimiento de inventario (`stock.move.line`) que registran dónde se encuentra físicamente cada serie en cada momento.

## 5. Operaciones de Recepción con Registro de Trazabilidad (`WH/IN`)

Cuando un producto con seguimiento entra en el almacén mediante un albarán de compra o reposición, Odoo bloquea la validación del documento hasta que el usuario desglosa la identidad de las unidades recibidas.

### 5.1. Entrada de Artículos con Número de Serie Único

1. En el albarán `WH/IN`, la línea del producto demandará una cantidad entera (por ejemplo, `3 unidades` de un cuadro ciclista).

2. Haz clic en el botón de **Operaciones detalladas** (icono de lista con lápiz o botón superior de la vista).

3. Odoo exige crear o asignar un número de serie distinto para cada unidad recibida:

   - Fila 1: Serie `SN-VELO-2026-001` (Cantidad hecha: `1,00`).

   - Fila 2: Serie `SN-VELO-2026-002` (Cantidad hecha: `1,00`).

   - Fila 3: Serie `SN-VELO-2026-003` (Cantidad hecha: `1,00`).![Asignación de números de serie en la recepción WH/IN](assets/images/59_recepcion_asignar_series.png "Figura 59: Ventana de operaciones detalladas en recepción asignando números de serie individuales a cada unidad")

> **Herramienta de asignación automática:** Odoo 18 incorpora botones de generación masiva (*Assign Serial Numbers*), permitiendo introducir un prefijo base y un contador para generar series consecutivas con un solo clic.

### 5.2. Entrada de Artículos Gestionados por Lote

En productos con seguimiento por lotes:

- Si entran `50 botes` de líquido lubricante fabricados conjuntamente, no es necesario generar 50 líneas.

- Se crea una única línea indicando el nombre del lote (ejemplo: `LOT-LUB-2026-B12`) y en el campo de cantidad se asignan las `50,00` unidades completas.

- Si la remesa contiene material de dos fabricaciones distintas, se desglosan dos líneas vinculadas a lotes independientes (ejemplo: 30 unidades del lote A y 20 unidades del lote B).

## 6. Operaciones de Salida y Expedición de Series (`WH/OUT`)

Al confirmar un pedido de venta de un artículo con trazabilidad:

1. El sistema genera el albarán de entrega `WH/OUT`.

2. Para poder validar el envío y rebajar el stock, el operario de almacén debe seleccionar qué números de serie físicos concretos se están extrayendo físicamente de la estantería:

   - En el botón de operaciones detalladas, se despliega el listado de números de serie disponibles en las ubicaciones internas.

   - Se seleccionan las unidades exactas que se empaquetan en el bulto.

3. Si el operario intenta validar la entrega dejando series sin asignar o intentando registrar un identificador inexistente en el almacén, Odoo detiene la operación mediante un error de validación de existencias.![Selección de números de serie en la orden de entrega WH/OUT](assets/images/60_entrega_seleccion_series.png "Figura 60: Selección de números de serie específicos para salida en el albarán de entrega")

## 7. Informes de Trazabilidad Ascendente y Descendente

La principal ventaja del control estricto de trazabilidad es la capacidad de auditar cualquier incidente técnico, reclamación de garantía o alerta de calidad en cuestión de segundos.

Acceso: **Inventario → Productos → Lotes / Números de serie** (o desde la ficha del propio lote, haciendo clic en el botón inteligente **Trazabilidad**).

El informe de trazabilidad de Odoo 18 ofrece una vista en árbol bidireccional:

### 7.1. Trazabilidad Ascendente (*Upstream Traceability*)

- **Dirección del análisis:** Desde el cliente final hacia el proveedor de origen.

- **Caso de uso:** Un cliente acude a la tienda con una bicicleta cuyo cuadro de carbono presenta una fisura. Mediante su número de serie, consultamos el informe y averiguamos:

  - Qué día se le vendió y en qué factura (`INV/...`).

  - En qué albarán de entrega salió (`WH/OUT/...`).

  - Cuándo llegó al almacén, en qué pedido de compra (`PO/...`) y a qué proveedor concreto se le compró (`WH/IN/...`).

### 7.2. Trazabilidad Descendente (*Downstream Traceability*)

- **Dirección del análisis:** Desde el proveedor o lote defectuoso hacia los clientes impactados.

- **Caso de uso:** Un fabricante de lubricantes o componentes nos notifica que el lote `LOT-LUB-2026-B12` contenía una partida con defectos de estanqueidad.

  - El informe descendente muestra de inmediato qué parte del lote sigue depositada en las estanterías del almacén (para inmovilizarla) y qué clientes recibieron unidades de dicho lote, permitiendo emitir una campaña de sustitución proactiva.![Informe de trazabilidad en árbol de Odoo](assets/images/61_informe_trazabilidad_arbol.png "Figura 61: Informe de trazabilidad con la genealogía completa de movimientos de entrada, traspaso y salida del lote o serie")
