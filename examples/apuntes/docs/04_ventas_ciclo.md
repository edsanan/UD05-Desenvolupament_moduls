# 04. Ciclo de Venta y Gestión de Pedidos

---

## 1. El Flujo de Ventas en Odoo 18

### 1.1. Arquitectura del Ciclo Comercial

El ciclo de ventas en Odoo abarca desde el primer contacto comercial con el cliente hasta el cobro de la venta. En un ERP integrado, cada fase del ciclo repercute en tiempo real sobre los módulos de inventario y contabilidad:

- **Presupuesto / Cotización (*Quotation*):** Documento informativo sin efectos contables ni vinculación de stock.
- **Pedido de venta (*Sales Order* - SO):** Contrato en firme que reserva existencias en almacén y planifica la logística de salida.
- **Albarán de entrega (*Delivery Order* / `WH/OUT`):** Movimiento físico que descuenta mercancía de las ubicaciones internas.
- **Factura de cliente (*Customer Invoice*):** Reconocimiento contable y fiscal del ingreso y de la deuda del cliente.
- **Registro de cobro (*Payment*):** Conciliación financiera contra el diario de banco o caja.![Diagrama del ciclo comercial completo](assets/images/23_ventas_ciclo_completo.png "Flujo comercial integrado en Odoo: Cotización -> Pedido -> Envío -> Factura -> Cobro")

### 1.2. Modelos ORM Involucrados

Desde la perspectiva del modelo de datos de Odoo:

- `sale.order`: Almacena la cabecera del presupuesto o pedido (cliente, condiciones de pago, fecha, tarifas).
- `sale.order.line`: Cada una de las líneas que detallan producto, cantidad, precio unitario, impuestos y descuento.
- `stock.picking`: Albarán logístico generado automáticamente tras la confirmación de la venta.
- `account.move`: Asiento contable y documento de facturación emitido tras la entrega.

---

## 2. De la Cotización al Pedido de Venta en Firme

### 2.1. Creación de un Presupuesto

Acceso: **Ventas → Pedidos → Presupuestos → Nuevo**.![Listado de Presupuestos de Venta](assets/images/24_ventas_listado_presupuestos.png "Listado de cotizaciones con estados y totales comerciales")

Al confeccionar una cotización indicamos:

- **Cliente (`partner_id`):** Contacto o empresa compradora.
- **Direcciones dinámicas:** Dirección de factura y dirección de entrega (si difieren).
- **Vencimiento:** Fecha límite de validez de la oferta.
- **Condiciones de pago:** Plazos pactados (ej. *Inmediato*, *30 días*, *Fin de mes*).
- **Líneas del pedido:** Artículos cotizados, cantidades y precios.![Formulario de Nuevo Presupuesto](assets/images/25_ventas_nuevo_presupuesto_catalogo.png "Formulario de cotización con botón de acceso al catálogo visual")

> **Uso del Catálogo Visual:** Al pulsar sobre el botón **Catálogo**, Odoo abre una vista Kanban interactiva donde es posible filtrar por categorías y atributos, añadiendo artículos al presupuesto con un solo clic.

### 2.2. Confirmación del Pedido y Reserva de Stock

Cuando el cliente aprueba la propuesta, el comercial hace clic en el botón superior **Confirmar**:

1. El estado del documento cambia de **Presupuesto** a **Pedido de venta** (`S000XX`).
2. El sistema consulta las existencias en almacén: las unidades demandadas pasan de estado libre a **Stock reservado**.
3. En la esquina superior derecha se activa el botón inteligente **Entrega** (*Delivery*), que vincula directamente con el albarán de salida `WH/OUT`.![Pedido Confirmado con Botón de Entrega](assets/images/26_ventas_pedido_confirmado_entrega.png "Pedido de venta confirmado enlazado con la orden de entrega en almacén")

---

## 3. Direcciones Diferenciadas de Entrega y Facturación

En el ámbito B2B es habitual que una empresa centralice la recepción de facturas en su sede fiscal pero solicite el envío de la mercancía a una nave logística, sucursal u obra.

### 3.1. Habilitación en los Ajustes del ERP

Para activar esta funcionalidad:

1. Ve a **Ajustes → Facturación / Contabilidad** (o **Ajustes → Ventas**).
2. Localiza el bloque **Facturas de cliente**.
3. Marca la casilla **Direcciones de clientes** (*Customer Addresses: Seleccione direcciones de factura y entrega específicas*).
4. Guarda la configuración.![Configuración de Direcciones Específicas](assets/images/27_ajustes_direcciones_clientes.png "Activación de direcciones diferenciadas de entrega y factura en los ajustes del sistema")

### 3.2. Parametrización en la Ficha del Contacto

Una vez activado:

1. Abre la ficha de cualquier empresa en **Contactos** o **Ventas → Pedidos → Clientes**.
2. En la pestaña **Contactos y direcciones**, haz clic en **Agregar**:
    - **Dirección de factura:** Domicilio fiscal para el documento tributario.
    - **Dirección de entrega:** Almacén o destino receptor de los bultos físicos.
3. Guarda los cambios.![Alta de Direcciones en la Ficha del Cliente](assets/images/28_contacto_direcciones_multiples.png "Definición de domicilios de entrega y factura en la ficha del contacto")

Al crear un presupuesto para dicho cliente, Odoo desglosa y precarga automáticamente ambos campos en la cabecera.![Presupuesto con Direcciones Desglosadas](assets/images/29_presupuesto_direcciones_desglosadas.png "Presupuesto de venta reflejando automáticamente sede fiscal y dirección de envío")

---

## 4. Modalidades de Selección de Variantes en Ventas

Cuando comercializamos productos con múltiples dimensiones (talla, color, acabado), Odoo 18 ofrece dos experiencias de interfaz para la toma de pedidos:

1. **Configurador de productos (*Product Configurator*):** Asistente modal que guía al vendedor paso a paso para seleccionar los valores de cada atributo y sugiere productos opcionales (venta cruzada).
2. **Entrada de cuadrícula de variantes (*Order Grid Entry*):** Matriz bidimensional que permite introducir cantidades para múltiples combinaciones simultáneamente.

### 4.1. Habilitación de la Cuadrícula

Acceso: **Ajustes → Ventas → Catálogo de productos**.
- Marca la casilla **Entrada de cuadrícula de variante** (*Order Grid Entry*).![Ajustes de Entrada en Cuadrícula](assets/images/30_ajustes_cuadricula_variantes.png "Habilitación de la cuadrícula de variantes en Ajustes de Ventas")

### 4.2. Configuración a Nivel de Plantilla de Producto

En la ficha del producto almacenable, dentro de la pestaña **Atributos y variantes**, encontramos el bloque inferior **Selección de variantes de ventas**:

- Selector **Configurador de productos**: Ideal para artículos unitarios complejos donde se selecciona una sola combinación por línea.
- Selector **Entrada de la cuadrícula de pedidos**: Ideal para distribución mayorista, moda o calzado donde un cliente solicita varias tallas y colores a la vez.![Selector de Modalidad de Variantes](assets/images/31_producto_selector_variantes_modo.png "Configuración del método de captura de variantes en la ficha del producto")

### 4.3. Experiencia Comparada de Introducción de Líneas

- **Ventana del Configurador:** Presenta botones radiales o selectores cromáticos para una única unidad, mostrando los sobrecostes asociados y productos complementarios:![Asistente del Configurador de Producto](assets/images/32_modal_configurador_producto.png "Asistente del configurador de producto con opciones y sobrecostes")

- **Ventana de la Cuadrícula:** Despliega una tabla de doble entrada (ej. Color en filas vs. Talla en columnas), permitiendo teclear las unidades exactas en cada celda:![Matriz de Cuadrícula de Pedido](assets/images/33_modal_cuadricula_variantes.png "Matriz bidimensional de variantes para carga rápida de unidades")

---

## 5. Gestión Logística de Salida y Albaranes (`WH/OUT`)

### 5.1. Operativa en Almacén

Tras confirmar el pedido, el personal de logística no trabaja sobre la orden de venta, sino sobre el albarán de entrega:

1. Acceso directo mediante el botón **Entrega** del pedido (o desde **Inventario → Operaciones → Entregas**).
2. El documento `WH/OUT/XXXXX` muestra los artículos solicitados en la columna **Demanda**.
3. Al preparar físicamente los paquetes, se introducen las unidades reales en la columna **Cantidad**.
4. Pulsa en **Validar**: el estado pasa a **Hecho** (*Done*).![Validación de Entrega en Almacén](assets/images/34_albaran_entrega_validacion.png "Albarán de salida WH/OUT en estado Hecho tras validar la expedición")

### 5.2. Envíos Parciales y Pedidos Pendientes (*Backorders*)

Si no hay stock suficiente para cubrir la demanda total:
- Odoo permite validar únicamente las unidades disponibles.
- Al validar, el sistema pregunta si se desea crear un **Pedido pendiente (*Backorder*)**:
    - **Crear pedido pendiente:** Divide la entrega en dos albaranes. Las unidades restantes quedan en espera para cuando entre nuevo stock.
    - **No crear pedido pendiente:** Cancela el saldo restante de la entrega.

---

## 6. Políticas de Facturación: Cantidades Pedidas vs. Entregadas

El momento en que un pedido puede facturarse viene determinado por la **Política de facturación** configurada en la ficha de cada producto (pestaña *Información general* o *Ventas*):

- **Cantidades pedidas (*Ordered quantities*):** La factura se puede emitir inmediatamente tras la confirmación de la venta, antes de que el almacén prepare la mercancía (habitual en venta de servicios o pedidos bajo prepago).
- **Cantidades entregadas (*Delivered quantities*):** El botón *Crear factura* permanecerá inactivo o no generará líneas de cobro hasta que el albarán `WH/OUT` haya sido validado en almacén. Evita facturar mercancía no expedida.

---

## 7. Emisión de Factura y Gestión del Cobro

### 7.1. Generación del Borrador de Factura

Una vez cumplida la política de facturación:

1. En el pedido de venta, pulsa en el botón superior **Crear factura**.
2. Odoo genera un registro en el modelo `account.move` en estado **Borrador**.
3. En este borrador es posible revisar la fecha contable, condiciones de pago y cuentas de ingreso asignadas.
4. Al hacer clic en **Confirmar**:
    - La factura adquiere numeración oficial correlativa (ej. `INV/2026/0000X`).
    - Se genera el apunte contable oficial en el Libro Diario de Ventas.
    - El estado del documento cambia a **Publicado**.![Borrador y Publicación de Factura](assets/images/35_factura_borrador_a_confirmada.png "Borrador de factura de cliente validado y publicado con asiento contable")

### 7.2. Registro del Pago y Conciliación Financiera

Cuando el cliente transfiere o abona el importe:

1. En la factura publicada, haz clic en el botón superior **Registrar pago**.
2. En la ventana emergente:
    - Selecciona el **Diario** financiero (Banco o Caja).
    - Comprueba el importe cobrado y la fecha de cobro.
3. Haz clic en **Crear pago**:
    - Odoo genera el apunte en el modelo `account.payment`.
    - La factura queda marcada con el distintivo verde **En proceso de pago** o **PAGADA**.
    - El saldo de la cuenta de clientes queda conciliado contra la cuenta de tesorería.![Factura Pagada y Conciliada](assets/images/36_factura_pagada_cintillo.png "Factura de cliente en estado Pagada con trazabilidad bancaria")

---

## 8. Estrategias de Descuento en Pedidos de Venta

### 8.1. Habilitación de Descuentos

Acceso: **Ajustes → Ventas → Precio**.
- Marca la casilla **Descuentos** (*Ofrezca descuentos en las líneas de los pedidos de venta*).![Ajustes de Descuentos en Ventas](assets/images/37_ajustes_ventas_descuentos.png "Habilitación de descuentos en líneas de venta en los ajustes")

### 8.2. Modalidades de Aplicación

Con los descuentos activos, al pie de las líneas del presupuesto se incorpora el botón **Descuento**:![Botón de Descuento en Presupuesto](assets/images/38_presupuesto_boton_descuento.png "Botón directo de aplicación de descuento en el formulario de presupuesto")

Al pulsarlo, se abre una ventana modal con tres modalidades operativas:

1. **En todas las líneas del pedido:** Aplica el porcentaje indicado en la columna `Desc.%` de cada producto de forma proporcional.
2. **Descuento global:** Agrega una línea especial de producto negativo cuyo importe equivale al porcentaje pactado sobre el total de la base imponible, agrupando según los tipos de IVA presentes.
3. **Importe fijo:** Añade una línea con una reducción monetaria absoluta directa (ej. -50,00 €).![Modal de Selección de Descuento](assets/images/39_modal_aplicar_descuento.png "Opciones de descuento: En todas las líneas, Global porcentual o Importe fijo")