# Práctica 04: Ciclo Completo de Ventas, Logística de Expedición y Facturación

---

## Contexto Operativo: "Velociraptor Bikes & Sport"

Nuestra distribuidora ciclista ya cuenta con catálogo parametrizado, inventario inicial y tarifas de aprovisionamiento pactadas con los proveedores. En esta práctica abordaremos la actividad del departamento de ventas y su impacto directo en el almacén y en administración.

A lo largo de este bloque práctico aprenderás a:

- Configurar las opciones avanzadas de ventas (direcciones específicas de clientes, cuadrícula de variantes y descuentos comerciales).
- Crear clientes corporativos complejos con sedes fiscales y almacenes de entrega separados.
- Presupuestar artículos mediante el **Configurador de productos** y la **Entrada en cuadrícula de variantes**.
- Gestionar la reserva de stock, validación de albaranes de salida (`WH/OUT`) y tramitación de envíos parciales con pedidos pendientes (*Backorders*).
- Emitir la factura de cliente aplicando políticas de facturación y registrar el cobro bancario.
- Aplicar descuentos en línea, globales e importes fijos.

---

## Práctica 1: Configuración de Parámetros Comerciales en el Sistema

Antes de iniciar la operativa, es necesario activar las opciones del módulo de Ventas que utilizaremos.

1. **Direcciones diferenciadas de clientes:**
    - Accede a **Ajustes → Facturación / Contabilidad** (o **Ajustes → Ventas**).
    - En el bloque **Facturas de cliente**, marca la casilla **Direcciones de clientes** (*Customer Addresses*).
    - Pulsa en **Guardar**.

2. **Entrada de variantes en cuadrícula:**
    - Ve a **Ajustes → Ventas**.
    - En la sección **Catálogo de productos**, activa la casilla **Entrada de cuadrícula de variante** (*Order Grid Entry*).

3. **Descuentos en líneas de venta:**
    - En la misma pantalla de **Ajustes → Ventas**, dentro de la sección **Precio**, activa la casilla **Descuentos**.
    - Pulsa en **Guardar**.

- **Cómo verificar:** Abre un presupuesto borrador nuevo y comprueba que en la cabecera aparecen los campos independientes para *Dirección de factura* y *Dirección de entrega*, y que al pie de las líneas se muestra el botón **Descuento**.

---

## Práctica 2: Alta de Cliente B2B con Sedes Fiscal y Logística Separadas

Daremos de alta a un club ciclista cliente habitual que centraliza su contabilidad en su sede social pero recibe el material en su taller de entrenamiento.

1. Navega a **Ventas → Pedidos → Clientes → Nuevo** (o mediante la aplicación **Contactos**).
2. Cumplimenta los datos de la empresa principal:
    - Tipo: **Compañía** - Nombre: `Club Ciclista Mariola Riders`
    - Dirección: `Plaza Mayor, 14`
    - Código Postal y Ciudad: `46870 Ontinyent`
    - Provincia / País: `Valencia / España`
    - NIF: `ESG96541238`
3. En la pestaña **Contactos y direcciones**, pulsa en el botón **Agregar**:
    - **Registro 1 (Sede Fiscal):**
        - Selecciona el selector superior: **Dirección de factura**.
        - Nombre del contacto: `Administración y Finanzas`
        - Dirección: `Plaza Mayor, 14 (Despacho 2)`
        - Ciudad: `46870 Ontinyent`
        - Pulsa en **Guardar y nuevo**.
    - **Registro 2 (Nave Logística / Taller):**
        - Selecciona el selector superior: **Dirección de entrega**.
        - Nombre del contacto: `Nave Taller Mariola`
        - Dirección: `Polígono Industrial El Pla, Nave 8B`
        - Ciudad: `46870 Ontinyent`
        - Pulsa en **Guardar y cerrar**.
4. Guarda la ficha del cliente.

- **Cómo verificar:** En la pestaña *Contactos y direcciones* de `Club Ciclista Mariola Riders` deben figurar dos tarjetas vinculadas, una con el distintivo de factura y otra con el de entrega.

---

## Práctica 3: Modalidades de Selección de Variantes en Productos

Configuraremos las dos plantillas de producto creadas en temas anteriores para que utilicen experiencias de venta distintas.

1. **Configurador de Producto (Selección unitaria):**
    - Entra en **Inventario → Productos → Productos** y abre la ficha del `Casco Ruta Enduro Carbon`.
    - Pestaña **Atributos y variantes**.
    - En el bloque inferior **Selección de variantes de ventas**, selecciona la opción **Configurador de productos**.
    - Guarda la ficha.

2. **Entrada en Cuadrícula (Selección mayorista multidimensional):**
    - Abre la ficha del `Maillot Técnico Verano Aero`.
    - Pestaña **Atributos y variantes**.
    - En el bloque inferior **Selección de variantes de ventas**, selecciona la opción **Entrada de la cuadrícula de pedidos**.
    - Guarda la ficha.

- **Cómo verificar:** Revisa que cada plantilla tenga guardada la modalidad correspondiente antes de generar el presupuesto.

---

## Práctica 4: Cotización Compleja y Comparativa de Métodos de Venta

Generaremos una oferta comercial formal para el club ciclista.

1. Navega a **Ventas → Pedidos → Presupuestos → Nuevo**.
2. En la cabecera:
    - **Cliente:** Selecciona `Club Ciclista Mariola Riders`.
    - Observa cómo Odoo rellena de forma automática:
        - *Dirección de factura:* `Club Ciclista Mariola Riders, Administración y Finanzas`.
        - *Dirección de entrega:* `Club Ciclista Mariola Riders, Nave Taller Mariola`.
    - **Condiciones de pago:** `30 días`.

3. **Añadir producto mediante el Configurador:**
    - En la pestaña **Líneas del pedido**, pulsa en **Agregar un producto** y selecciona `Casco Ruta Enduro Carbon`.
    - Comprueba que se abre la ventana emergente **Configure su producto**.
    - Selecciona: Talla `M (54-58cm)` y Color `Negro Mate`.
    - Cantidad: `2`.
    - Pulsa en **Confirmar**.

4. **Añadir productos mediante la Entrada en Cuadrícula:**
    - Pulsa nuevamente en **Agregar un producto** y selecciona `Maillot Técnico Verano Aero`.
    - Comprueba que el sistema abre una matriz bidimensional con las tallas del maillot.
    - Introduce las siguientes cantidades en las celdas:
        - Talla S: `2` - Talla M: `6` - Talla L: `4` - Talla XL: `2` - Haz clic en **Confirmar**.
    - *Resultado:* El asistente desglosará automáticamente cuatro líneas independientes en la tabla del pedido, una por cada variante, con sus precios específicos calculados.

5. **Añadir consumible mediante el Catálogo Visual:**
    - Pulsa en el botón **Catálogo** situado sobre la tabla de líneas.
    - Busca el `Aceite lubricante para cadenas 100ml`.
    - Pulsa dos veces en el botón `+` para añadir `2 unidades`.
    - Pulsa en el botón superior **Volver al presupuesto**.

- **Cómo verificar:** Comprueba que el presupuesto contiene 7 líneas de producto perfectamente detalladas con sus bases imponibles y el cálculo global de impuestos (21% IVA).

---

## Práctica 5: Aplicación de Políticas de Descuento

Probaremos los mecanismos de descuento sobre la oferta en curso.

1. **Descuento por línea:**
    - Localiza la línea correspondiente al `Maillot Técnico Verano Aero (Talla M)`.
    - En su columna **Desc.%**, teclea manualmente un `10,00`.
    - Comprueba que el subtotal de esa línea se recalcula reduciendo un 10%.

2. **Uso del Asistente de Descuentos:**
    - Pulsa en el botón **Descuento** situado en la parte inferior derecha del formulario de pedido.
    - En la ventana modal, analiza las opciones disponibles:
        - *En todas las líneas del pedido:* Aplica un porcentaje masivo.
        - *Importe fijo:* Aplica una rebaja monetaria cerrada.
        - *Descuento global:* Añade una línea negativa de regularización.
    - Selecciona **En todas las líneas del pedido**, introduce un `5` % y pulsa en **Aplicar**.

- **Cómo verificar:** Revisa la columna `Desc.%` de todas las líneas del pedido: ahora todas deben reflejar el 5% de descuento comercial aplicado uniformemente.

---

## Práctica 6: Confirmación de Venta y Gestión de Expedición en Almacén

1. Haz clic en el botón superior **Confirmar**.
2. El documento se convierte en el pedido formal `S000XX` y se activa el Smart Button **Entrega** (1 Albarán).
3. Pulsa sobre el botón inteligente **Entrega** para inspeccionar el albarán de salida `WH/OUT/XXXXX` generado en Inventario.
4. Comprueba los datos logísticos:
    - **Dirección de entrega:** Debe figurar `Club Ciclista Mariola Riders, Nave Taller Mariola`.
    - **Documento de origen:** La referencia de nuestro pedido de venta.
    - **Estado del albarán:** En estado **Listo** si hay existencias disponibles para satisfacer la demanda.

---

## Práctica 7: Simulación de Envío Parcial y Gestión de Pedido Pendiente (*Backorder*)

Supongamos que en la preparación de pedidos nos encontramos con que solo disponemos físicamente de 4 maillots de la talla M en lugar de los 6 comprometidos.

1. En el albarán `WH/OUT`, en la pestaña **Operaciones**:
    - Localiza la línea de `Maillot Técnico Verano Aero (M)`.
    - Modifica la columna **Cantidad** (unidades preparadas) fijando un valor de `4,00` en lugar de `6,00`.
    - En el resto de las líneas, deja las cantidades completas según lo demandado.
2. Haz clic en el botón superior **Validar**.
3. Odoo detectará que se procesa menos mercancía de la solicitada y mostrará la ventana emergente **¿Desea crear un pedido pendiente (Backorder)?**:
    - Selecciona la opción **Crear pedido pendiente** (*Create Backorder*).

- **Cómo verificar:**
    - El albarán actual pasa al estado **Hecho** (*Done*).
    - Vuelve a la pantalla del pedido de venta `S000XX`.
    - Comprueba que el botón superior **Entrega** ahora marca **2 Entregas**: el albarán completado y un nuevo albarán en espera con los 2 maillots pendientes de expedir.
    - En la tabla de líneas del pedido, la columna **Entregado** refleja con exactitud las unidades efectivamente salidas del muelle.

---

## Práctica 8: Facturación Según Cantidades Entregadas y Cobro Bancario

1. **Emisión de la Factura de Cliente:**
    - Desde la ficha del pedido de venta confirmado, haz clic en **Crear factura**.
    - En la ventana modal, elige **Factura normal** y pulsa en **Crear y ver factura**.
    - Odoo genera el borrador de factura (`account.move`).
    - Observa que en la cabecera del documento fiscal figura el cliente fiscal (`Club Ciclista Mariola Riders, Administración y Finanzas`).
    - Comprueba las líneas de la factura: en el caso del Maillot Talla M, Odoo factura únicamente las **4 unidades entregadas**, protegiendo a la empresa de cobrar artículos no expedidos.

2. **Validación y Publicación:**
    - Revisa la fecha contable y haz clic en **Confirmar**.
    - El documento pasa a estado **Publicado** y adquiere su número de factura oficial (ej. `INV/2026/0000X`).

3. **Registro del Pago:**
    - El cliente nos hace una transferencia bancaria para abonar la factura emitida.
    - En la factura publicada, pulsa en el botón superior **Registrar pago**.
    - En la ventana modal:
        - Diario: `Banco`
        - Importe: El total íntegro de la factura.
        - Método de pago: `Manual`
    - Haz clic en **Crear pago**.

- **Cómo verificar:** 
    - Comprueba que sobre la factura aparece el distintivo verde **PAGADA** o **En proceso de pago**.
    - Regresa al pedido de venta original y comprueba que su estado general de facturación se actualiza de forma automática.