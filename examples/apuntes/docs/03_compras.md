# 03. Compras y Tarifas de Proveedor

---

## 1. Introducción al Módulo de Compras en Odoo 18

### 1.1. Gestión de Aprovisionamiento en el ERP

El módulo de **Compras** (*Purchase*) gestiona la adquisición de bienes, materias primas y servicios requeridos para la actividad de la empresa. En un ERP integrado como Odoo, las compras no operan de forma aislada, sino estrechamente acopladas con:

- **Inventario:** La confirmación de un pedido de compra genera automáticamente un albarán de recepción (`WH/IN/...`) pendiente de validar en el almacén de destino.
- **Facturación y Contabilidad:** Las recepciones validadas habilitan el registro y cotejo de facturas de proveedor (*3-way matching*).
- **Ventas y Fabricación:** Las roturas de existencias o reglas de stock mínimo disparan solicitudes de abastecimiento automáticas dirigidas a compras.

### 1.2. Ciclo Operativo de Compra

El flujo comercial de compras sigue una serie de estados secuenciales:

1. **Solicitud de presupuesto (*Request for Quotation* - RfQ):** Documento borrador enviado a uno o varios proveedores para consultar precios, plazos y disponibilidad. No tiene implicaciones contables ni de stock.
2. **Pedido de compra (*Purchase Order* - PO):** Tras aceptar las condiciones, se confirma la orden. El sistema reserva la expectativa de entrada y genera el documento de recepción en almacén.
3. **Recepción de mercancía:** El personal de almacén inspecciona y valida las unidades físicas recibidas.
4. **Factura de proveedor (*Vendor Bill*):** Se genera y valida la factura cotejando las unidades facturadas con las efectivamente recepcionadas.![Flujo operativo de Compras](assets/images/14_compras_flujo_rfq_po.png "Ciclo de compra en Odoo 18: De RfQ a Pedido Confirmado")

---

## 2. Listas de Precios de Proveedor (`product.supplierinfo`)

### 2.1. Relación Muchos a Muchos entre Productos y Proveedores

En la operativa empresarial cotidiana:

- Una empresa mantiene relaciones con **múltiples proveedores para un mismo artículo**, asegurando continuidad de suministro y capacidad de negociación.
- Los proveedores aplican **tarifas escalonadas por volumen** (descuentos por cantidad), plazos de entrega variables y actualizan periódicamente sus catálogos de precios.

En el modelo de datos de Odoo, esta relación se implementa a través del modelo relacional intermedio **`product.supplierinfo`**. Cada registro de este modelo vincula un proveedor (`res.partner`) con una plantilla de producto (`product.template`) o variante específica (`product.product`).![Pestaña de Compra en la Ficha de Producto](assets/images/15_producto_pestana_compra.png "Tabla de proveedores y condiciones en la ficha del producto")

### 2.2. Campos Clave de la Tarifa de Proveedor

Al acceder a la ficha de cualquier producto almacenable o consumible, dentro de la pestaña **Compra**, podemos parametrizar las siguientes condiciones:

- **Proveedor (`partner_id`):** Empresa o contacto que suministra el material.
- **Código de producto del proveedor (`product_code`):** Referencia interna propia que usa el proveedor en su catálogo o factura, a menudo distinta de nuestra referencia interna.
- **Nombre de producto del proveedor (`product_name`):** Descripción propia del proveedor.
- **Cantidad mínima (`min_qty`):** Umbral mínimo de unidades que impone el proveedor para aplicar dicho precio o tramitar la orden.
- **Precio (`price`):** Importe monetario base por unidad acordado.
- **Descuento (%) (`discount`):** Porcentaje de rebaja aplicable sobre el precio unitario base según volumen o convenio.
- **Moneda (`currency_id`):** Divisa en la que factura el proveedor (ej. EUR, USD).
- **Plazo de entrega (*Delivery Lead Time* - `delay`):** Número estimado de días desde que se envía el pedido de compra hasta que la mercancía entra en almacén (clave para el cálculo de fechas de reabastecimiento).
- **Vigencia (Fecha de inicio y fin):** Rango de fechas durante el cual las tarifas pactadas tienen validez legal.

> **Regla de precedencia:** Si un producto tiene varios proveedores asignados, el que figure en la **primera posición de la lista** (secuencia más baja) será considerado el proveedor principal por defecto al dispararse compras automáticas.

---

## 3. Gestión Masiva: Exportación e Importación de Tarifas

Cuando los proveedores publican catálogos con cientos de referencias o aplican subidas anuales de precios, la actualización manual registro a registro resulta ineficiente. Odoo permite exportar e importar las tarifas masivamente en formatos **XLSX** o **CSV**.

Acceso al modelo centralizado: **Compras** → **Configuración** → **Listas de precios de proveedor** (o activando la vista desde Inventario).

### 3.1. Estructura de la Plantilla de Exportación

Para generar una plantilla limpia y compatible con la importación:

1. Accede al listado de listas de precios de proveedor.
2. Selecciona uno o varios registros de prueba.
3. Haz clic en **Acción** → **Exportar**.
4. Marca obligatoriamente la casilla: **"Quiero actualizar datos (exportación compatible con importación)"**.![Exportación Compatible con Importación](assets/images/16_exportar_listas_proveedor.png "Configuración de campos para exportación masiva de tarifas")

Los campos imprescindibles en la plantilla de exportación son:

- `id`: Identificador externo del registro de precio de proveedor.
- `partner_id/id`: ID externo del proveedor en el sistema.
- `partner_id`: Nombre legible del proveedor (solo para referencia humana en el archivo).
- `product_tmpl_id`: Plantilla de producto vinculada.
- `product_code`: Código del producto según el proveedor.
- `min_qty`: Cantidad mínima para aplicar la tarifa.
- `price`: Precio unitario.
- `discount`: Descuento comercial en porcentaje.
- `delay`: Plazo de entrega en días naturales.
- `company_id`: Compañía titular del registro.

### 3.2. Estrategia de Actualización (*Update*) vs. Inserción (*Insert*)

El comportamiento del motor de importación de Odoo depende críticamente de la presencia o ausencia del campo **`id` (ID externo)** en las filas del archivo Excel o CSV:

| Campo `id` en la fila | Acción realizada por Odoo | Caso de uso típico |
|:--- |:--- |:--- |
| **Relleno** (ej. `__export__.product_supplierinfo_45_...`) | **UPDATE (Actualización):** Odoo busca el registro existente con ese ID exacto y sobrescribe los valores (precio, descuento, plazo). | Actualización anual de tarifas de productos ya existentes. |
| **Vacío / En blanco** | **INSERT (Creación):** Odoo genera un nuevo registro de precio de proveedor en la tabla `product_supplierinfo`. | Alta de nuevos proveedores o nuevos tramos por cantidad. |

```text
Estructura representativa de un archivo de tarifas:

id                                          partner_id/id           product_tmpl_id      product_code  min_qty   price    discount  delay
__export__.product_supplierinfo_45_d9732    base.res_partner_12     [E-COM07] Gabinete   GAB-G-001     20.00     790.00   5.00      3
                                            base.res_partner_18     [FURN_0269] Silla    SIL-N-001      1.00     115.00   0.00      5
```

En el ejemplo anterior:
- La primera fila **actualiza** el precio y condiciones de un gabinete ya existente para el proveedor `base.res_partner_12`.
- La segunda fila, al carecer de identificador en la columna `id`, **inserta** un nuevo proveedor y precio para la silla de oficina.![Estructura del archivo de importación](assets/images/17_excel_estructura_tarifas.png "Ejemplo de archivo estructurado para inserción y actualización simultánea")

---

## 4. Proceso de Importación y Control de Mapeos

### 4.1. Carga del Fichero y Mapeo de Columnas

Para ejecutar la carga de datos:

1. En la vista de **Listas de precios de proveedor**, pulsa en el botón de engranaje → **Importar registros** (o el botón directo **Importar**).
2. Sube el archivo `.xlsx` o `.csv`.
3. Odoo emparejará automáticamente los encabezados con los campos del ORM.![Pantalla de Mapeo de Campos](assets/images/18_importar_mapeo_columnas.png "Mapeo de columnas de archivo a campos del ORM")

### 4.2. Descarte de Columnas Ambiguas: `partner_id` vs. `partner_id/id`

Un error frecuente al importar datos relacionales en Odoo es intentar importar simultáneamente el nombre comercial y el identificador:

- La columna `partner_id` contiene el texto visible (ej. *Azure Interior*). Si existen dos empresas con nombres similares o variaciones ortográficas, la importación puede fallar o vincular el contacto equivocado.
- La columna `partner_id/id` contiene el identificador unívoco de la base de datos (ej. `base.res_partner_12`).

> **Buena práctica técnica:** En la pantalla de importación, selecciona **"Para importar, seleccione un campo..."** (o desmarca la columna) en la cabecera correspondiente al nombre legible `partner_id`, dejando activo **únicamente el mapeo sobre `partner_id/id`** (*Proveedor / ID externo*).

### 4.3. Prueba de Validación y Ejecución

Antes de consolidar los cambios en la base de datos:

1. Haz clic en el botón superior **Probar** (*Test*).
2. Odoo simulará la inserción/actualización de cada tupla en una transacción temporal de base de datos.
3. Si el sistema devuelve el mensaje en azul **"Todo parece correcto"**, pulsa en **Importar**.

---

## 5. Auditoría y Comprobación de Precios Actualizados

Tras completar la importación masiva:

1. Navega a **Inventario** → **Productos** → **Productos**.
2. Abre la ficha de los artículos afectados (por ejemplo, *Gabinete grande* o *Silla de oficina negra*).
3. Entra en la pestaña **Compra**:

    - Comprueba que la lista de proveedores refleja las nuevas líneas importadas.
    - Verifica que los precios unitarios, descuentos porcentuales escalonados por cantidad y códigos del proveedor coinciden con la información del archivo.![Verificación de Tarifas Importadas](assets/images/19_comprobacion_tarifas_producto.png "Comprobación de las tarifas y proveedores actualizados en la ficha del producto")

---

## 6. Integración de Tarifas con las Reglas de Reabastecimiento

Cuando Odoo ejecuta el planificador de compras (o se pulsa el botón **Reponer** desde inventario):

- El sistema evalúa el **proveedor en primera posición** dentro de la pestaña Compra.
- Si la reposición supera la **Cantidad mínima** fijada en alguna de las reglas de proveedor, el sistema aplica automáticamente el precio más ventajoso y el descuento correspondiente en la Solicitud de Presupuesto (RfQ).
- El plazo de entrega (*delay*) suma los días pactados a la fecha de emisión del pedido para calcular la **Fecha programada de llegada** al muelle de recepción.

---

## 7. Automatización del Aprovisionamiento (Inventario y Compras)

### 7.1. El Puente Operativo: Ruta de Compra y Proveedor Principal

Para que el módulo de Inventario pueda transferir una necesidad de stock hacia el módulo de Compras, deben cumplirse tres condiciones en la ficha del producto:

- **Tipo de producto:** Configurado como **Bienes** con la casilla **Rastrear inventario** marcada (producto almacenable).
- **Ruta de aprovisionamiento activa:** En la pestaña **Inventario**, dentro del bloque **Rutas**, debe estar seleccionada la opción **Comprar**.
- **Proveedor asignado:** En la pestaña **Compra**, debe figurar al menos un proveedor con su tarifa base. Si existen varios, Odoo seleccionará el que ocupe la **primera posición** de la lista (secuencia más prioritaria).![Ruta Comprar en Ficha de Producto](assets/images/20_ruta_comprar_inventario.png "Configuración de la ruta Comprar en la pestaña Inventario")

### 7.2. Disparo Manual: Desde la Pantalla de Reposición

Cuando una regla de stock mínimo tiene el disparador configurado como **Manual**, el sistema no emite órdenes sin supervisión humana:

1. El stock pronosticado cae por debajo del umbral mínimo de seguridad.
2. Navega a **Inventario** → **Operaciones** → **Reposición**.
3. Odoo presenta una línea de advertencia indicando:
    - El producto o variante en rotura.
    - La cantidad sugerida a ordenar para alcanzar el stock máximo fijado.
    - El proveedor asignado por defecto.
4. Al hacer clic en el botón **Pedir una vez** (*Order Once*):
    - Odoo busca si ya existe una Solicitud de Presupuesto (**RfQ**) en estado borrador con ese mismo proveedor.
    - Si existe, añade una nueva línea al presupuesto existente para agrupar costes de envío.
    - Si no existe, genera una nueva **RfQ** en **Compras** → **Órdenes** → **Solicitudes de presupuesto**.![Panel de Reposición Manual](assets/images/21_panel_reposicion_compras.png "Ejecución de reposición manual hacia una solicitud de presupuesto")

### 7.3. Disparo Automático: El Planificador de Odoo (*Scheduler*)

Si la regla de reabastecimiento tiene el disparador configurado como **Automático**:

- Odoo evalúa periódicamente las existencias mediante una acción planificada interna (cron `ir.cron` denominado *Procurement: run scheduler*).
- En el instante en que el stock pronosticado cruza a la baja el límite mínimo, el sistema crea o actualiza automáticamente la **RfQ** en el módulo de Compras, sin requerir intervención manual desde el panel de reposición.
- Desde **Inventario** → **Operaciones** → **Ejecutar planificador**, los administradores pueden forzar la ejecución inmediata de este cálculo sin esperar al ciclo programado del sistema.

### 7.4. El Ciclo Completo de Validación

Una vez generada la Solicitud de Presupuesto fruto de la regla de inventario:

1. **Revisión en Compras:** El responsable de compras entra en **Compras** → **Solicitudes de presupuesto**, revisa precios y condiciones, y pulsa en **Confirmar pedido** (*Confirm Order*). La RfQ pasa al estado **Pedido de compra** (`PO`).
2. **Generación del Albarán:** En ese mismo instante, Odoo genera en segundo plano un albarán de recepción en Inventario (`WH/IN/...`) en estado **Listo**.
3. **Entrada en Almacén:** El equipo de almacén abre **Inventario** → **Operaciones** → **Recepciones**, comprueba la mercancía física y pulsa en **Validar**.
4. **Cierre de Ciclo:** Las unidades recibidas pasan a sumarse de inmediato al **Stock real**, solventando la rotura y actualizando la valoración económica de las existencias.![Cierre del Ciclo Compras a Inventario](assets/images/22_rfq_a_recepcion_stock.png "Trazabilidad completa: Desde el Pedido de Compra al Albarán de Recepción")