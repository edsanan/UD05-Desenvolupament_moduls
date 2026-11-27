# Práctica 06: Gestión Avanzada de Almacén y Trazabilidad en Odoo 18

---

## Contexto de la Empresa: "Velociraptor Bikes & Sport"

En esta práctica trabajaremos con la parte más avanzada del almacén de la empresa. Hasta ahora hemos gestionado productos de forma generalista y hemos configurado compras y ventas estándar. Sin embargo, el negocio de bicicletas, repuestos, componentes y consumibles presenta escenarios más complejos:

- Productos comprados en embalajes mayores, pero gestionados internamente en metros o unidades.
- Material con trazabilidad obligatoria por número de serie único para bicicletas, cuadros y unidades de alto valor.
- Productos con seguimiento por lote para lubricantes, disolventes y consumibles producidos en tandas.
- Necesidad de impedir la validación de albaranes cuando faltan series o lotes asignados.
- Auditoría total de la cadena de suministro en caso de defectos, devoluciones o garantías.

El objetivo del taller es dominar la lógica de unidades de medida, conversiones de stock, trazabilidad por series y lotes, y análisis de inventario con reportes de trazabilidad ascendente y descendente.

---

## Práctica 1: Activación de Unidades de Medida y Configuración del Sistema

### 1.1. Objetivo

Activar la funcionalidad de unidades de medida para poder gestionar compras y ventas en magnitudes distintas a la unidad base del almacén.

### 1.2. Instrucciones de trabajo

1. Accede a **Ajustes → Ventas → Catálogo de productos** o a **Ajustes → Inventario → Productos**.
2. Localiza la opción **Unidades de medida**.
3. Marca la casilla correspondiente.
4. Pulsa en **Guardar**.

- **Cómo verificar:** Abre la ficha de un producto y comprueba que en la pestaña **Información general**, junto a **Precio de venta** y **Coste**, aparece el selector contextual con la unidad actual, por ejemplo, **por [Unidades]**.

### 1.3. Concepto clave

La unidad de medida no siempre coincide con la forma de compra del proveedor ni con la forma de venta al cliente. Odoo permite distinguir entre:

- La unidad base del almacén y de venta: `uom_id`.
- La unidad de compra con proveedor: `uom_po_id`.

Estas dos unidades deben pertenecer a la misma categoría dimensional para que Odoo pueda convertir cantidades y precios correctamente.

---

## Práctica 2: Configuración de Categorías y Unidades de Medida

### 2.1. Objetivo

Entender la arquitectura interna de las unidades de medida en Odoo 18 y crear la base conceptual para compras en embalaje mayorista y ventas fraccionadas.

### 2.2. Instrucciones de trabajo

1. En Odoo, accede a **Inventario → Configuración → Categorías de Unidades de medida**.
2. Revisa alguna categoría existente por ejemplo:
    - `Unidad`
    - `Longitud / Distancia`
    - `Peso`
    - `Volumen`
3. Comprueba que cada categoría tiene:
    - Una **unidad base** de referencia.
    - Un **ratio** que define la relación con el resto de unidades.
4. Crea o valida las siguientes unidades de ejemplo según corresponda:
    - `Unidad` → referencia con ratio `1,00`
    - `Docena` → ratio `12,00`
    - `Metro (m)` → referencia con ratio `1,00`
    - `Bobina 50m` → ratio `50,00`
    - `Centímetro (cm)` → ratio `100,00`

### 2.3. Regla de trabajo

- Las conversiones solo pueden realizarse dentro de una misma categoría dimensional.
- Por ejemplo, no es válido convertir automáticamente metros en litros sin una categoría compatible.

### 2.4. Verificación

Comprueba que una bobina de 50 metros puede expresarse como `50,00 m`, mientras que una unidad suelta puede cuadrar con la lógica de stock general de la empresa.

---

## Práctica 3: Configuración de Productos con Unidades de Medida Diferenciadas

### 3.1. Objetivo

Configurar un producto con una unidad de venta e inventario base distinta de la unidad de compra con proveedores.

### 3.2. Caso de negocio

La empresa compra materiales en embalajes mayoristas, pero el almacén los gestiona en metros o unidades base.

### 3.3. Instrucciones de trabajo

1. Abre la ficha del producto `Aceite lubricante para cadenas 100ml` (o crea uno nuevo de tipo **Bienes**).
2. En la pestaña **Información general**:
    - Localiza la fila de **Precio de venta** y observa el selector textual que aparece a su derecha: **por [Unidades]**.
    - Haz clic directamente sobre la palabra **Unidades** para desplegar el selector de unidad de medida base (`uom_id`) y elige la magnitud adecuada para el almacén (por ejemplo, `m` o `Unidades`).
    - Comprueba que el campo **Coste** adopta automáticamente esa misma unidad de referencia.
3. Cambia a la pestaña **Compra**.
4. En el bloque inferior **Facturas de proveedores**, localiza el campo **Unidad de medida de compra** (`uom_po_id`).
5. Asigna la unidad con la que suministra el distribuidor (por ejemplo, `Bobina 100m`, `Caja de 12` o `Pack`).
6. Recuerda la regla fundamental: la unidad elegida en Compra debe pertenecer obligatoriamente a la misma categoría dimensional (Longitud, Unidad, etc.) que la seleccionada en Información general.

### 3.4. Verificación

- Si se selecciona `Caja` en compra y `Unidad` en almacén, el sistema puede convertir cantidades siempre que ambos elementos pertenezcan a la misma categoría.
- Si se intenta combinar categorías distintas, Odoo no permitirá la conversión automática.

---

## Práctica 4: Compra en Embalajes Mayoristas y Conversión Automática a Unidad Base

### 4.1. Objetivo

Simular una compra en embalaje mayorista para comprobar que Odoo traduce automáticamente la cantidad a la unidad base del almacén.

### 4.2. Caso de negocio

La empresa compra una bobina de 50 metros de cinta reflectante (debes dar de alta este producto, configurar el rastreod e inventario, ponerle un precio de venta y asignarle un precio de proveedor en la pestaña **Compra**). Internamente, el almacén gestiona el stock en metros, no en bobinas.

### 4.3. Instrucciones de trabajo

1. Navega a **Compras → Pedidos → Solicitudes de presupuesto**.
2. Crea un nuevo pedido de compra.
3. Añade la cinta reflectante.
4. En la línea del pedido, indica una cantidad de compra como: `2 Bobinas de 50m`
5. Confirma el pedido y valida la recepción.
6. Revisa el albarán de entrada `WH/IN`.

### 4.4. Resultado esperable

Odoo debe convertir la cantidad de embarque a la unidad base de almacén y reflejar la cantidad equivalente en la unidad interna del almacén.

Ejemplo:

- 2 bobinas x 50 m = 100 m

En la recepción, el sistema muestra la conversión y actualiza el stock real del almacén en la unidad del producto.

### 4.5. Verificación

Comprueba:

- Que la recepción se valida correctamente.
- Que el stock a mano se incrementa en la unidad base del almacén.
- Que la valoración del coste se calcula con la conversión aplicada.

---

## Práctica 5: Venta y Consumo Fraccionado en Tienda y Taller

### 5.1. Objetivo

Entender cómo Odoo gestiona ventas, fraccionamiento y consumo de material cuando el inventario se mantiene en una unidad base pero el cliente compra en fracciones.

### 5.2. Instrucciones de trabajo

1. Crea un presupuesto de venta desde **Ventas → Pedidos → Presupuestos → Nuevo**.
2. Selecciona un cliente, por ejemplo `Club Ciclista Mariola Riders`.
3. Añade la cinta reflectante.
4. Introduce una cantidad menor que la unidad de compra, por ejemplo: - `3 metros`
5. Comprueba que Odoo recalcula el importe conforme al stock disponible.
6. Convierte la operación en albarán y valida la salida.

### 5.3. Verificación

- El sistema debe consultar el stock disponible en la unidad interna del almacén.
- La operación debe respetar la disponibilidad real del producto.
- Si el material no está disponible en la cantidad pedida, el albarán no podrá validarse.

---

## Práctica 6: Activación de Trazabilidad y Configuración Guiada de Productos (Lotes vs. Series)

### 6.1. Objetivo

Activar a nivel de sistema el subsistema de trazabilidad de Odoo 18 y dar de alta dos productos nuevos en el catálogo de "Velociraptor Bikes & Sport" configurando, de forma guiada y sin ambigüedades, las dos modalidades de rastreo: por lotes de fabricación y por número de serie único.

> **Regla de integridad en Odoo 18:** Odoo bloquea la modificación del método de seguimiento en productos que ya cuentan con movimientos de existencias o saldos previos. Por esta razón, la trazabilidad debe definirse siempre al crear la ficha del producto antes de generar su primera compra o recepción.

---

### 6.2. Paso 1: Habilitación Global en los Ajustes del Sistema

1. Accede a la aplicación general **Ajustes** y haz clic en el menú lateral **Inventario** (o bien desde **Inventario → Configuración → Ajustes**).
2. Desplázate hacia abajo hasta localizar el bloque titulado **Trazabilidad**.
3. Marca la casilla **Lotes y números de serie** (*Obtenga una trazabilidad completa de proveedores a clientes*).
4. Haz clic en el botón morado **Guardar** situado en la esquina superior izquierda.

- **Cómo verificar:** Comprueba que en la barra de navegación superior de **Inventario**, dentro del menú desplegable **Productos**, ahora figura una nueva opción llamada **Lotes/Números de serie**.

---

### 6.3. Paso 2: Creación de Producto Gestionado por Lotes (Químicos y Consumibles)

Daremos de alta un consumible de taller que se adquiere en partidas de fabricación donde todas las unidades comparten una misma fecha de envasado y control de calidad.

1. Navega a **Inventario → Productos → Productos**.
2. Haz clic en el botón superior **Nuevo**.
3. En el campo principal de nombre, escribe: `Líquido Sellante Tubeless 500ml`.
4. En la pestaña **Información general**, completa los siguientes campos:
   - **Tipo de producto:** Asegúrate de que está marcado el botón radial **Bienes**.
   - **Rastrear inventario:** Marca la casilla de verificación.
   - **Selector de seguimiento (desplegable a la derecha de la casilla):** Haz clic y selecciona **Por lotes**.
   - **Precio de venta:** Introduce `14,95 €`.
   - **Coste:** Introduce `6,00 €`.
5. Cambia a la pestaña **Compra**:
   - En la sección **Proveedores**, haz clic en **Agregar una línea**.
   - **Proveedor:** Selecciona `Iberian Bike Components S.A.`.
   - **Precio:** Introduce `6,00 €`.
6. Haz clic en el icono de guardar (o pulsa fuera del formulario para autoguardado).

- **Cómo verificar:** En la pestaña **Información general** del producto, confirma que la casilla **Rastrear inventario** permanece marcada y a su derecha aparece visible el texto **Por lotes**.

---

### 6.4. Paso 3: Creación de Producto Gestionado por Número de Serie Único (Bicicletas de Competición)

Daremos de alta una bicicleta de alta gama en la que cada ejemplar físico debe contar obligatoriamente con su propio número de bastidor irrepetible para control de garantías y revisiones técnicas.

1. Mantente en **Inventario → Productos → Productos** y haz clic de nuevo en **Nuevo**.
2. En el nombre del producto, escribe: `Bicicleta Gravel Carbon Apex 1`.
3. En la pestaña **Información general**, cumplimenta exactamente:
   - **Tipo de producto:** Selecciona **Bienes**.
   - **Rastrear inventario:** Marca la casilla de verificación.
   - **Selector de seguimiento (desplegable a la derecha de la casilla):** Selecciona **Por número de serie único**.
   - **Precio de venta:** Introduce `2.499,00 €`.
   - **Coste:** Introduce `1.400,00 €`.
4. Cambia a la pestaña **Compra**:
   - En **Proveedores**, haz clic en **Agregar una línea**.
   - **Proveedor:** Selecciona `Bicicletas del Levante S.L.`.
   - **Precio:** Introduce `1.400,00 €`.
5. Guarda la ficha del producto.

- **Cómo verificar:** En la pestaña **Información general** de `Bicicleta Gravel Carbon Apex 1`, comprueba que el selector junto a **Rastrear inventario** muestra **Por número de serie único**.

---

### 6.5. Verificación de la Práctica

Para asegurar que ambas fichas han quedado preparadas para las prácticas de movimientos de almacén:

1. Ve a **Inventario → Productos → Productos**.
2. En la barra de búsqueda superior, escribe `Gravel` y pulsa Enter para abrir la ficha de la `Bicicleta Gravel Carbon Apex 1`.
   - Comprueba que en la cabecera del formulario los botones inteligentes muestran **Stock real: 0,00 Unidades** y que el seguimiento está fijado en **Por número de serie único**.
3. Vuelve a la lista de productos y abre la ficha de `Líquido Sellante Tubeless 500ml`.
   - Comprueba que el stock inicial está en `0,00 Unidades` y que su seguimiento indica **Por lotes**.

---

## Práctica 7: Trazabilidad por Lotes en Recepción y Salida

### 7.1. Objetivo

Configurar y validar un producto gestionado por lotes para controlar tandas de producción o compras agrupadas.

### 7.2. Instrucciones de trabajo

1. Selecciona el producto del líquido sellante.
2. En la ficha del producto, asegúrate de que la casilla **Rastrear inventario** está activada y la opción seleccionada es **Por lotes**.
3. Genera un pedido de compra para una remesa de producto.
4. Al validar la recepción, crea un lote con un identificador claro, por ejemplo:
    - `LOT-LUB-2026-B12`
    - `LOT-REF-2026-01`
5. En el albarán de entrada (`WH/IN`), asigna la cantidad total al lote.

### 7.3. Verificación

- El stock de ese producto queda asociado al lote.
- El lote permanece vinculado a todas las operaciones posteriores.
- Si se recibe una segunda remesa, Odoo deberá crear otro lote distinto.

---

## Práctica 8: Trazabilidad por Número de Serie Único en Recepción

### 8.1. Objetivo

Aprender a asignar series físicas a cada unidad recibida para productos de valor elevado o identificables individualmente.

### 8.2. Instrucciones de trabajo

1. Selecciona la bicicleta **Gravel**.
2. Genera un albarán de compra o recepción `WH/IN` para ese producto.
3. Abre la vista de **Operaciones detalladas**.
4. Asigna un número de serie específico para cada unidad recibida, por ejemplo:
    - `SN-VELO-2026-001`
    - `SN-VELO-2026-002`
    - `SN-VELO-2026-003`
5. Valida la recepción.

### 8.3. Verificación

- Cada unidad recibe un número único.
- Odoo bloquea la validación si faltan series o si se intentan registrar cantidades sin asignación.
- El stock se mantiene asociado a cada serie concreta y no a un saldo global indistinto.

---

## Práctica 9: Bloqueo de Validación en Albaranes de Salida (`WH/OUT`)

### 9.1. Objetivo

Comprobar que Odoo impide la salida de materiales si no se seleccionan las series o lotes adecuados.

### 9.2. Instrucciones de trabajo

1. Crea un presupuesto de venta para un producto con trazabilidad por serie o lote.
2. Selecciona el cliente y añade la cantidad correspondiente.
3. Confirma la venta y genera el albarán de salida `WH/OUT`.
4. En la vista de **Operaciones detalladas** intenta validar el documento sin seleccionar la serie o lote correcto.
5. Intenta continuar con la validación.

### 9.3. Resultado esperado

Odoo debe bloquear la validación del albarán y mostrar un aviso de que faltan series o lotes responsables del stock que se intenta sacar.

### 9.4. Verificación

- Si la serie no está disponible en almacén, la salida no se valida.
- Si se intenta entregar una cantidad superior a la disponible, el sistema impide la operación.
- La trazabilidad evita errores de inventario físico y de control documental.

---

## Práctica 10: Reglas de Reposición y Pedido Automático

### 10.1. Objetivo

Configurar una regla de reabastecimiento para confirmar que Odoo puede sugerir automáticamente una compra basada en el límite mínimo y máximo de stock.

### 10.2. Instrucciones de trabajo

1. Abre la ficha del producto `Bomba de pie para taller PRO`.
2. Localiza el botón inteligente **Reabastecimiento** o accede a **Inventario → Operaciones → Reposición**.
3. Comprueba que existe una regla de abastecimiento asociada.
4. Ajusta la cantidad mínima y máxima si es necesario.
5. Modifica el stock físico del artículo por debajo del mínimo establecido.
6. Ejecuta la operación de reposición.

### 10.3. Resultado esperado

Odoo debe sugerir una compra con la cantidad necesaria para alcanzar el nivel máximo del stock.

### 10.4. Verificación

- La regla de reabastecimiento debe aparecer en **Inventario → Operaciones → Reposición**.
- La cantidad sugerida debe ser autónoma y calculada según los parámetros definidos.
- Se puede convertir esa sugerencia en un pedido de compra siguiendo el flujo habitual.

---

## Práctica 11: Auditoría de Trazabilidad Ascendente y Descendente

### 11.1. Objetivo

Auditar el historial completo de procedencia y destino de una unidad física específica (número de serie) y de una partida de consumibles (lote) mediante los informes genealógicos de Odoo 18.

---

### 11.2. Instrucciones de Trabajo

#### Caso A: Trazabilidad Ascendente de una Bicicleta (Reclamación de Garantía)
Imaginemos que un cliente acude al taller con una rotura en el cuadro de la `Bicicleta Gravel Carbon Apex 1` correspondiente al bastidor `SN-VELO-2026-001`.

1. Navega a **Inventario → Productos → Lotes/Números de serie**.
2. Localiza en el listado la serie **GRAVEL-2026-002** y haz clic sobre ella para abrir su registro.
3. En la cabecera superior del formulario, pulsa sobre el botón inteligente **Trazabilidad** (icono de árbol de movimientos).
4. Analiza la genealogía ascendente desplegada:
   - Identifica el albarán de salida hacia el cliente final (`WH/OUT/...`) y la orden de venta vinculada (`S000...`).
   - Sigue la rama hacia el origen: localiza el albarán de recepción (`WH/IN/...`) donde entró la mercancía y la orden de compra al proveedor (`P000...`) de `Bicicletas del Levante S.L.`.

#### Caso B: Trazabilidad Descendente de Consumible (Alerta de Calidad por Lote)
El proveedor `Iberian Bike Components S.A.` nos informa de un defecto de fábrica en el lote de sellante `LOT-LUB-2026-B12`. Necesitamos conocer qué existencias quedan en el almacén y qué clientes lo han adquirido.

1. Navega a **Inventario → Productos → Lotes/Números de serie**.
2. Abre la ficha del lote **LOT-LUB-2026-B12**.
3. Haz clic en el botón inteligente **Trazabilidad**.
4. Haz clic en **Expandir todo** para ver las ramificaciones del lote:
   - Comprueba las unidades que continúan ubicadas en la estantería interna (`WH/Stock`).
   - Identifica los albaranes de salida (`WH/OUT`) que hayan entregado botes de este lote a clientes para proceder a su notificación.

---

### 11.3. Verificación de la Práctica

- En la vista de trazabilidad de `GRAVEL-2026-002`, comprueba que al hacer clic sobre el código de cualquier albarán (`WH/IN` o `WH/OUT`) o documento (`P000...` o `S000...`), Odoo abre directamente el documento original asociado.
- Confirma que la cantidad restante en stock dentro del informe coincide con el saldo físico de `Inventario → Informes → Stock`.

### 11.4. Trazabilidad descendente

Se analiza el recorrido desde el lote o la serie defectuosa hacia los clientes o ubicaciones afectadas.

Ejemplo:

- Un lote de lubricante presenta anomalías.
- El informe muestra:
  - Cuántas unidades quedan en almacén.
  - Qué clientes recibieron ese lote.
  - Qué movimientos comparten el mismo lote.

### 11.5. Verificación

- El informe debe permitir identificar la línea de origen exacta, el movimiento de entrada y la salida posterior.
- El sistema debe mostrar el conjunto completo del historial operativo del lote o la serie.

---
