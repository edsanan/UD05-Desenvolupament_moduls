# 05. Tarifas y Listas de Precios de Venta

---

## 1. Fundamentos de las Listas de Precios en Odoo 18

### 1.1. Propósito Estratégico en el ERP

En cualquier entorno comercial, aplicar un precio de venta único y rígido para todo el catálogo resulta inviable. Las empresas precisan adaptar sus ofertas según el perfil del comprador, el volumen de compra, acuerdos contractuales o campañas estacionales. 

El módulo de **Ventas** de Odoo da respuesta a esta necesidad mediante las **Listas de Precios** (*Pricelists*), permitiendo:

- **Segmentación de clientes:** Establecer condiciones diferenciadas según el canal comercial (mayoristas, minoristas, distribuidores oficiales, clientes VIP o empleados).
- **Escalado por volumen (*B2B Tiered Pricing*):** Recompensar las compras al por mayor fijando importes unitarios decrecientes a medida que aumenta la cantidad demandada.
- **Campañas promocionales temporales:** Automatizar promociones (rebajas de verano, promociones especiales) mediante fechas de inicio y expiración sin modificar el precio base de la ficha del producto.
- **Estrategias dinámicas de margen:** Calcular precios de venta dinámicos aplicando márgenes comerciales y recargos fijos directamente sobre el coste de aprovisionamiento o sobre tarifas de referencia.![Beneficios estratégicos de las listas de precios](assets/images/40_tarifas_resumen_estrategico.png "Estrategia de segmentación, gestión eficiente y promociones con tarifas")

### 1.2. Arquitectura y Modelo de Datos ORM

A nivel de base de datos relacional y arquitectura ORM, el motor de tarifas de Odoo se estructura sobre dos modelos esenciales:

1. **`product.pricelist` (Cabecera de la tarifa):** Define la entidad global de la lista de precios. Contiene el nombre descriptivo (ej. *Tarifa Mayoristas*), la moneda de cotización (`currency_id`), la compañía (`company_id`), las restricciones territoriales o grupos de países y la **política de visualización de descuentos**.
2. **`product.pricelist.item` (Reglas de cálculo individuales):** Representa cada una de las líneas y directivas de precio vinculadas a la cabecera. Cada registro define las condiciones de disparo (producto, variante, categoría o catálogo global, cantidad mínima y vigencia temporal) y el algoritmo matemático de cálculo aplicable.

---

## 2. Niveles de Configuración en el Sistema

Odoo permite ajustar la complejidad del motor de precios según la madurez operativa de la organización.

Acceso: **Ajustes → Ventas → Precio**.

Para utilizar tarifas, se debe marcar la casilla **Listas de precios** (*Pricelists*). Una vez habilitada, el sistema ofrece dos modalidades excluyentes de funcionamiento:![Ajustes de Listas de Precios en Ventas](assets/images/41_ajustes_ventas_listas_precios.png "Configuración del motor de listas de precios en Ajustes de Ventas")

### 2.1. Modalidad A: Múltiples precios por producto (*Multiple prices per product*)

Es el modo simplificado. Se concibe para empresas con políticas de precio estáticas:

- Permite fijar precios cerrados por producto o variante condicionados únicamente por una **cantidad mínima**.
- Un mismo artículo puede tener varios escalones de precio fijo dentro de una lista (ej. de 1 a 9 unidades a 20,00 €, a partir de 10 unidades a 18,00 €).
- No admite rebajas porcentuales automáticas ni cálculos basados en márgenes o costes.

### 2.2. Modalidad B: Reglas de precio avanzadas (*Advanced price rules - discounts, formulas*)

Es el modo corporativo y profesional de Odoo:

- Desbloquea un motor de cálculo algorítmico capaz de evaluar tres métodos: **Precio fijo**, **Porcentaje de descuento** o **Fórmulas dinámicas**.
- Permite aplicar directivas de precio sobre cuatro niveles de alcance: catálogo global (*Todos los productos*), *Categoría de producto*, *Plantilla de producto* o *Variante de producto específica*.
- Permite vincular el precio de venta final al coste real del producto o a otra tarifa base, parametrizando márgenes mínimos y máximos de seguridad y redondeos comerciales.

---

## 3. Visualización y Políticas de Descuento

Acceso al listado centralizado: **Ventas → Productos → Listas de precios**.![Listado General de Listas de Precios](assets/images/42_ventas_listado_listas_precios.png "Vista general de listas de precios configuradas con su política y divisa")

Al crear o editar una lista de precios (`product.pricelist`), en su pestaña **Configuración**, encontramos el bloque **Descuentos**, donde se establece la **Política de descuento** (*Discount Policy*):![Configuración de la Política de Descuento](assets/images/43_tarifa_politica_descuento.png "Opciones de política de descuento: incluido en el precio vs desglose visible")

### 3.1. Descuento incluido en el precio (*Discount included in the price*)

- **Comportamiento:** Odoo calcula el precio final resultante de la regla y lo estampa directamente en la columna **Precio unitario** de la línea del presupuesto o pedido de venta.
- **Efecto visual:** La columna **Desc.%** permanece a cero.
- **Caso de uso:** Tarifas para clientes finales (B2C), donde no se desea revelar el precio de catálogo ni dar la sensación de un descuento concedido manualmente, sino mostrar el precio cerrado aplicable.

### 3.2. Mostrar al cliente el precio público y el descuento (*Show to customer the public price and the discount*)

- **Comportamiento:** En la línea del pedido, Odoo mantiene en la columna **Precio unitario** el precio base público del producto y traslada la rebaja calculada a la columna **Desc.%** como un descuento explícito.
- **Efecto visual:** El cliente visualiza en el presupuesto impreso o PDF el precio original tachado o de referencia y el porcentaje de ahorro que se le concede.
- **Caso de uso:** Relaciones B2B, distribuidores o clientes VIP, donde interesa hacer patente el beneficio contractual acordado frente al consumidor general.

---

## 4. Gestión de Precios en Modalidad Simple

Bajo la modalidad de **Múltiples precios por producto**, la asignación de reglas de precio cerrado puede realizarse de forma bidireccional:

### 4.1. Definición desde la propia Lista de Precios

1. Entra en **Ventas → Productos → Listas de precios** y abre la tarifa deseada (ej. *Clientes VIP*).
2. En la pestaña **Reglas de precio**, haz clic en **Agregar una línea**.
3. Selecciona el **Producto** (o la **Variante** concreta si aplica).
4. Especifica la **Cantidad mínima** y el **Precio** unitario fijado.![Añadir Precios desde la Lista de Precios](assets/images/44_tarifa_reglas_modo_simple.png "Líneas de precio fijo por cantidad en la pestaña Reglas de precio de la tarifa")

### 4.2. Definición directa desde la Ficha del Producto

Para agilizar el trabajo sin salir del catálogo:

1. Ve a **Inventario** o **Ventas → Productos → Productos** y abre la ficha del artículo (ej. *Gabinete grande*).
2. En la cabecera superior, haz clic en el botón inteligente (**Smart Button**) **Precios adicionales** (*Extra Prices* / Reglas de precio).
3. Pulsa en **Nuevo**:
    - Selecciona la **Lista de precios** de destino (ej. *Clientes VIP*).
    - Introduce la **Cantidad** mínima y el **Precio** acordado.
4. Al guardar, el registro se sincroniza de forma inmediata en la tabla de la tarifa correspondiente.![Asignar Precio de Tarifa desde la Ficha del Producto](assets/images/45_producto_boton_precios_adicionales.png "Configuración de precios de tarifa mediante el botón inteligente Precios adicionales")

---

## 5. Asignación y Prioridad de Tarifas en Clientes

¿Cómo sabe Odoo qué precio aplicar a cada cliente al emitir un presupuesto?

### 5.1. Vinculación en la Ficha del Contacto

Cada empresa o contacto (`res.partner`) dispone de una tarifa asignada por defecto:

1. Abre la ficha del cliente en **Ventas → Pedidos → Clientes** (o en la aplicación **Contactos**).
2. Accede a la pestaña **Ventas y compras**.
3. En la sección **Ventas**, localiza el campo **Lista de precios** y selecciona la tarifa asignada (ej. *Clientes VIP (EUR)*).![Asignación de Lista de Precios en Ficha de Cliente](assets/images/46_cliente_asignar_lista_precios.png "Selección de la tarifa por defecto en la pestaña Ventas y compras del cliente")

### 5.2. Impacto Dinámico en el Presupuesto de Venta

Al crear una nueva cotización:

- **Sin tarifa específica:** Si el cliente tiene la tarifa estándar, los artículos se cargarán con el precio de catálogo base público.![Presupuesto con Tarifa General](assets/images/47_presupuesto_tarifa_general.png "Cotización aplicando el precio unitario estándar sin rebajas")

- **Con tarifa personalizada:** En cuanto se selecciona un cliente con tarifa VIP asignada, Odoo conmuta automáticamente el campo **Lista de precios** de la cabecera. Al agregar los productos cotizados, el precio unitario se sustituye al instante por el valor fijado en dicha lista sin requerir intervención manual del comercial.![Presupuesto con Tarifa VIP](assets/images/48_presupuesto_tarifa_vip.png "Cotización aplicando automáticamente el precio reducido de la tarifa del cliente")

---

## 6. Motor de Reglas Avanzadas de Precio

Al activar en Ajustes la opción **Reglas de precio avanzadas**, el formulario de cada línea de tarifa (`product.pricelist.item`) se transforma para ofrecer tres métodos de cómputo sobre cuatro niveles de granularidad.![Formulario de Creación de Regla Avanzada](assets/images/49_modal_regla_avanzada_general.png "Selector de método de cálculo y condiciones de aplicación en reglas avanzadas")

### 6.1. Ámbitos de Aplicación (*Condiciones*)

Toda regla avanzada exige definir sobre qué segmento del catálogo surte efecto:

- **Todos los productos:** Aplica a la totalidad de las existencias de la empresa (ideal para rebajas generales del 10% en toda la tienda).
- **Categoría de producto:** Aplica a una rama completa del árbol taxonómico (`product.category`), heredándose en todas sus subcategorías.
- **Producto:** Afecta a todas las variantes de una plantilla concreta (`product.template`).
- **Variante de producto:** Restringe la regla a un único SKU (`product.product`).

Asimismo, cada regla puede acotarse mediante:
- **Cantidad mínima:** Umbral de unidades en la línea del pedido para que la regla se dispare.
- **Validez (Fecha de inicio y fin):** Ventana temporal de vigencia (crucial para promociones tipo Black Friday o campañas de temporada).

---

## 7. Métodos de Cálculo en Reglas Avanzadas

### 7.1. Método 1: Precio Fijo (*Fixed Price*)

Establece una cantidad monetaria fija independientemente del coste o precio base del producto.

- **Configuración:** Se indica el importe exacto en la divisa de la tarifa.
- **Aplicación:** Liquidaciones de stock a precio único, o cuando se desea fijar que cualquier artículo de una categoría de accesorios cueste exactamente 9,99 €.![Regla Avanzada con Precio Fijo](assets/images/50_regla_avanzada_precio_fijo.png "Configuración de cálculo por precio fijo en regla de tarifa")

### 7.2. Método 2: Descuento Porcentual (*Discount*)

Aplica una rebaja en porcentaje sobre el precio público de venta del artículo.

- **Configuración:** Se introduce el porcentaje en el campo **Descuento** (ej. `15.00` %).
- **Aplicación:** Tarifas de mayoristas estructuradas como *"Precio de venta público menos un 20%"*, o campañas promocionales directas sobre una familia de productos.![Regla Avanzada con Descuento Porcentual](assets/images/51_regla_avanzada_descuento.png "Configuración de cálculo por porcentaje de descuento")

---

## 8. El Motor de Fórmulas Dinámicas

El método **Fórmula** (*Formula*) es la herramienta de tarificación más potente de Odoo. Permite construir algoritmos de fijación de precios dinámicos combinando costes o precios base con descuentos, márgenes de seguridad y técnicas de redondeo psicológico.![Configuración Completa de una Fórmula de Tarifa](assets/images/52_regla_avanzada_formula_completa.png "Asistente de configuración de fórmula con desglose de parámetros y previsualización")

### 8.1. Parámetros de la Fórmula

Al seleccionar el cálculo por **Fórmula**, se configuran los siguientes campos:

1. **Basado en (*Based on*):** Origen del precio de referencia inicial sobre el que operará el algoritmo:
    - *Precio de venta:* Precio de catálogo fijado en la ficha del producto.
    - *Coste:* Precio de coste actual del artículo (`standard_price`). Permite implementar estrategias *Cost-Plus* (coste más margen).
    - *Otra lista de precios:* Encadena el cálculo sobre el resultado de una tarifa previa (ej. la tarifa VIP toma como base la tarifa Mayorista).
2. **Descuento (*Discount*):** Porcentaje a descontar sobre el precio de referencia base. Si se introduce un valor negativo (ej. `-20.00%`), actúa como un **recargo o incremento de margen**.
3. **Tarifa adicional (*Extra Fee*):** Importe monetario fijo que se suma (o se resta con signo negativo) tras aplicar el descuento.
4. **Método de redondeo (*Rounding Method*):** Ajusta el precio calculado al múltiplo más próximo especificado. Un valor de `0.10` redondea a decenas de céntimo; `1.00` redondea a unidades enteras; `0.05` redondea a monedas de 5 céntimos.
5. **Márgenes de seguridad (*Margins*):**
    - **Margen mínimo (*Min Margin*):** Beneficio bruto mínimo garantizado por encima del precio base.
    - **Margen máximo (*Max Margin*):** Límite superior que el incremento de precio no podrá sobrepasar nunca.

### 8.2. Formulación Matemática del Motor de Odoo

La evaluación secuencial que ejecuta el ORM de Odoo para obtener el precio unitario final se rige por la siguiente ecuación por fases:

```text
Precio_Base_Calculado = Precio_Referencia * (1 - Descuento / 100)

Precio_Con_Recargo = Precio_Base_Calculado + Tarifa_Adicional

Precio_Redondeado = Redondear(Precio_Con_Recargo, Metodo_Redondeo)
```

Posteriormente, si se han definido márgenes de control, Odoo acota el resultado:

```text
Margen_Real = Precio_Redondeado - Precio_Referencia

Si Margen_Minimo > 0 y Margen_Real < Margen_Minimo:
    Precio_Final = Precio_Referencia + Margen_Minimo

Si Margen_Maximo > 0 y Margen_Real > Margen_Maximo:
    Precio_Final = Precio_Referencia + Margen_Maximo
```

### 8.3. Análisis de un Caso Práctico de Fórmula

Tomemos el ejemplo representativo configurado en la plataforma:

- **Basado en:** *Precio de venta* (Supongamos un producto cuyo PVP base es de `100,00 €`).
- **Descuento:** `2.00 %`
- **Tarifa adicional:** `-0.01 €`
- **Método de redondeo:** `10.00 €`

**Resolución paso a paso del motor:**

1. Aplicación del descuento del 2%:
   ```text
   100.00 € * (1 - 0.02) = 98.00 €
   ```
2. Aplicación de la tarifa adicional (-0.01 €):
   ```text
   98.00 € + (-0.01 €) = 97.99 €
   ```
3. Si aplicamos redondeo comercial a múltiplos con compensación de céntimo, el sistema facilita la fijación automática de precios psicológicos terminados en `.99 €`, adaptando el importe a los umbrales de comercialización fijados por la compañía.