# 02. Inventario y Gestión de Stock

---

## 1. Introducción al Módulo de Inventario en Odoo 18

### 1.1. Fundamentos del Inventario en un ERP

El módulo de **Inventario** en Odoo no es un simple registro de existencias, sino un sistema integral de **gestión logística por partida doble**. De forma análoga a la contabilidad financiera, ningún producto se crea o se destruye de la nada: cualquier cambio de stock representa un movimiento de mercancía desde una **ubicación de origen** hacia una **ubicación de destino**.

Para un desarrollador DAM, comprender la arquitectura del inventario implica dominar:

- **La separación entre plantilla y variantes:** El modelo `product.template` (concepto global) frente a `product.product` (SKU físico concreto con stock real).
- **La estructura de almacenamiento:** Almacenes físicos subdivididos en ubicaciones jerárquicas y tipos de operaciones (recepciones, entregas, traslados).
- **El flujo de abastecimiento:** Cómo las operaciones de compra, venta o reposición disparan movimientos de existencias y reservas de material.

---

## 2. Almacenes y Ubicaciones

### 2.1. Definición de Almacenes Físicos

Un **Almacén** (`stock.warehouse`) representa el edificio o recinto físico real donde la empresa deposita sus mercancías.

Para consultar o registrar almacenes:

1. Navega a **Inventario** → **Configuración** → **Almacenes**.
2. Cada almacén dispone de:

    - **Nombre del almacén:** Denominación identificativa (ej. *Almacén Central*, *Proves SL*).
    - **Nombre corto (Código):** Abreviatura de hasta 5 caracteres (ej. `WH`, `ALM1`) que servirá de prefijo para las secuencias de albaranes (`WH/IN/...`, `WH/OUT/...`).
    - **Dirección de la compañía:** Entidad jurídica o sede asociada.![Configuración de Almacenes](assets/images/05_almacenes_configuracion.png "Configuración de almacenes en Odoo")

### 2.2. Tipos de Operaciones Logísticas

Cada almacén genera de forma automática sus propios flujos de trabajo (*Operation Types*):

- **Recepciones (*Receipts* / `IN`):** Mercancía que entra de proveedores hacia las ubicaciones internas.
- **Órdenes de entrega (*Delivery Orders* / `OUT`):** Mercancía que sale hacia los clientes.
- **Transferencias internas (*Internal Transfers*):** Movimientos entre estanterías o entre diferentes naves.

---

## 3. Categorías de Producto y Estrategias de Salida

### 3.1. Utilidad de las Categorías

Las **Categorías de Producto** (`product.category`) permiten organizar el catálogo jerárquicamente en árbol (`All / Saleable / Mantas`, `All / Saleable / Juegos de sábanas`). Además de ordenar la interfaz, son el elemento clave donde se parametrizan las reglas logísticas y las cuentas contables por defecto.

Acceso: **Inventario** → **Configuración** → **Categorías de producto**.![Configuración de Categoría de Producto](assets/images/06_categorias_producto.png "Configuración de categorías de producto y logística")

### 3.2. Parámetros Clave de una Categoría

Al crear una categoría mediante el botón **Nuevo**, configuramos:

- **Categoría padre:** Permite establecer una estructura jerárquica heredada.
- **Forzar estrategia de salida (*Removal Strategy*):** Define el criterio con el que Odoo retirará los artículos del almacén al preparar pedidos:

    - **FIFO (*First In, First Out*):** Lo primero que entra es lo primero que sale. Esencial para productos con caducidad o rotación continua.
    - **LIFO (*Last In, First Out*):** Lo último en entrar sale primero (restringido en varias normativas contables).
    - **Cercanía / Ubicación:** Prioriza vaciar ubicaciones más accesibles.

- **Método de coste:** Define la valoración contable del stock (*Precio estándar*, *Coste medio ponderado - AVCO*, o *FIFO*).
- **Propiedades de la cuenta:** Cuentas del Plan General Contable para ingresos (grupo 700) y gastos (grupo 600).

---

## 4. Gestión de Productos y Tipos de Artículo

### 4.1. Creación de un Producto en Odoo 18

Acceso: **Inventario** → **Productos** → **Productos** → Botón **Nuevo**.

En la ficha del producto encontramos los selectores de disponibilidad:

- **Puede ser vendido:** El artículo estará visible en presupuestos y pedidos de venta (módulo Ventas / TPV).
- **Puede ser comprado:** El artículo se podrá incluir en solicitudes de presupuesto y órdenes de compra a proveedores.![Ficha General de Producto](assets/images/07_producto_ficha_general.png "Creación de un producto almacenable en Odoo 18")

### 4.2. Tipos de Producto: Almacenable vs. Consumible vs. Servicio

En la pestaña **Información general**, el campo **Tipo de producto** determina el comportamiento del sistema:

- **Producto Almacenable (*Storable Product*):** Bien físico con control de existencias riguroso. Odoo monitoriza el stock real, las previsiones de entrega, los albaranes y permite emitir reglas de reposición automática.
- **Consumible (*Consumable*):** Producto físico para el cual **no se desea llevar un control de existencias** ni coste de inventario en almacén. El stock nunca entra en rotura; se asume disponibilidad ilimitada para expedir.
- **Servicio (*Service*):** Prestación intangible no almacenable (horas de consultoría, soporte, transporte). No genera ningún tipo de albarán o movimiento en inventario.

### 4.3. Precios, Coste e Impuestos

- **Precio de venta:** Importe base (sin impuestos o con IVA según la tarifa) al que se oferta al cliente final.
- **Impuestos de cliente:** Tipo impositivo aplicado por defecto en facturación (ej. 21% IVA).
- **Coste:** Precio unitario de adquisición o producción. Sirve de base para calcular el margen de beneficio en ventas y la valoración contable del inventario.

---

## 5. Variantes de Producto y Atributos

### 5.1. Diferencia entre Plantilla y Variante

En el modelo relacional de Odoo existen dos niveles fundamentales:

- `product.template` (**Plantilla de producto**): Representa el concepto global del artículo (ej. *Juego de sábanas PIMO*). Define el nombre común, tipo de producto, impuestos y categoría.
- `product.product` (**Variante física**): Representa cada combinación concreta de atributos (ej. *Juego de sábanas PIMO - 90cm, Color Perla*). Cada variante posee su propio código de barras, referencia interna, stock físico independiente y sobrecoste de venta.

!!! tip "Criterio de Diseño: ¿Atributo, Plantilla o Etiqueta?"
    Para evitar una explosión innecesaria de combinaciones en la base de datos (N x M x P), se recomienda seguir estas pautas arquitectónicas:

    - **Atributo de variante (`product.attribute`)**: Se utiliza exclusivamente cuando el cliente debe elegir entre dos o más opciones en el momento del pedido y cada opción descuenta stock de un registro físico independiente (ej. *Cama: 90cm, 105cm, 135cm* o *Color: Perla, Aqua*). Se aconseja no superar 2 dimensiones de atributos por producto.
    - **Plantilla independiente (`product.template`)**: Si cambia la naturaleza intrínseca, composición básica o gama del producto (ej. *Juego PIMO Algodón* frente a *Juego PIMO Satén*), deben crearse como dos plantillas distintas, cada una con sus variantes correspondientes de medida y color.
    - **Etiqueta de plantilla (`product.tag`)**: Para registrar propiedades transversales, materiales (*Algodón*, *Satén*), temporadas (*Verano*, *Invierno*) o certificaciones (*Ecológico*). Permite filtrar en catálogos, agrupar y emitir informes sin alterar la estructura de existencias ni forzar atributos artificiales de una sola opción.

### 5.2. Creación y Configuración de Atributos

Para parametrizar los atributos:

1. En la ficha del producto, accede a la pestaña **Atributos y variantes**.
2. Pulsa en **Agregar una línea** para elegir un atributo existente o crear uno nuevo. ![Creación de Atributos y Sobrecostes](assets/images/08_crear_atributo_valores.png "Configuración de atributos, valores y precio adicional")

Al configurar un atributo (ej. *Cama* o *Color*):

- **Tipo de pantalla:** Cómo lo visualizará el usuario (Botones de radio, Píldoras/etiquetas, Lista desplegable, Selector de Color).
- **Modo de creación de variantes:**

    - **Instantáneamente:** Genera automáticamente en la base de datos todas las combinaciones posibles nada más guardar la plantilla.
    - **Dinámicamente:** Crea la variante únicamente cuando un cliente o vendedor la selecciona por primera vez en un pedido.
    - **Nunca:** No desglosa variantes de inventario; el valor se introduce como nota personalizada en el pedido.

- **Valores de atributo y Precio adicional por defecto:**

    - Se definen los valores posibles (ej. `90cm`, `105cm`, `135cm`).
    - En la columna **Precio adicional**, se añade el incremento respecto al precio base de la plantilla (ej. el tamaño de 105cm añade +2,00 €, el de 135cm añade +4,00 €). ![Asignación de Variantes en la Plantilla](assets/images/09_producto_variantes_configuradas.png "Combinación de atributos en la plantilla del producto")

### 5.3. Navegación hacia las Variantes Creadas

Una vez guardada la plantilla, Odoo muestra en la cabecera un botón inteligente (**Smart Button**) con el número total de combinaciones generadas (ej. *16 Variantes*).

Haciendo clic en el botón **Variantes**:

1. Accedemos a la lista detallada de variantes (`product.product`).
2. Cada registro permite personalizar individualmente su **Referencia interna**, su **Código de barras** propio y consultar sus unidades de stock específicas. ![Listado de Variantes de Producto](assets/images/10_listado_variantes.png "Listado de variantes con referencias y stock")

---

## 6. Control de Stock: Conceptos y Operaciones de Reposición

### 6.1. Tipos de Stock: Real vs. Disponible vs. Pronosticado

Al analizar el inventario de cualquier producto o variante, Odoo maneja diferentes magnitudes clave:

- **Stock real (*On Hand*):** Unidades físicas que se encuentran físicamente depositadas en las estanterías del almacén en este momento.
- **Stock saliente / Reservado:** Unidades comprometidas en pedidos de venta confirmados o transferencias en curso que aún no han salido del muelle.
- **Stock entrante:** Unidades pendientes de recibir procedentes de pedidos de compra a proveedores validados o reposiciones manuales.
- **Stock disponible / Pronosticado (*Forecasted*):** Cálculo proyectado de inventario:

    Stock previsto = Stock real - Saliente + Entrante

### 6.2. Actualización Manual de Stock vs. Reposición

Desde la cabecera de la ficha del producto o variante disponemos de dos acciones directas:

1. **Actualizar la cantidad (*Update Quantity*):**
    - Ajuste directo de inventario por recuento físico (inventario inicial, rotura, regularización por pérdida).
    - Modifica de inmediato el stock real en la ubicación interna seleccionada.

2. **Reponer (*Replenish*):**
    - Genera una solicitud de abastecimiento puntual indicando la cantidad requerida y la fecha programada.
    - Si el producto tiene ruta de compra y un proveedor configurado, generará una Solicitud de Presupuesto (RfQ).
    - En abastecimiento manual directo, creará un albarán de recepción pendiente de validación. ![Ficha Individual de Variante](assets/images/11_variante_detalle_stock.png "Ficha individual de variante con acceso a actualización de stock")

### 6.3. Validación del Albarán de Recepción

Cuando el pedido o la reposición llega físicamente al almacén:

1. Accede a **Inventario** → **Operaciones** → **Recepciones**.
2. Localiza el albarán en estado **Listo** (ej. `WH/IN/00006` con documento de origen *Reposición manual*).
3. Pulsa sobre el registro para verificar las unidades recibidas en la columna **Cantidad**.
4. Haz clic en el botón superior **Validar**. El estado cambiará a **Hecho** (*Done*) y las unidades pasarán a sumarse inmediatamente al stock real. ![Validación de Recepción en Almacén](assets/images/12_validacion_albaran_recepcion.png "Albarán de recepción listo para validar y recepcionar stock")

---

## 7. Informes de Stock y Reglas de Reabastecimiento

### 7.1. Consulta Global del Inventario

Para auditar la disponibilidad de todo el catálogo en una única pantalla:

- Accede a **Inventario** → **Informes** → **Stock** (o **Ubicaciones**).

En esta vista tabular podemos:

- Agrupar o filtrar por **Categoría de producto** en el panel lateral izquierdo.
- Comparar en tiempo real el coste unitario, valor totalizado, stock real, unidades entrantes y unidades salientes reservadas.
- Disparar botones rápidos de **Reposición** para artículos bajo mínimos. ![Informe Global de Stock](assets/images/13_informe_global_stock.png "Vista general del informe de existencias agrupado por categoría")

### 7.2. Reglas de Reabastecimiento Automático (*Reordering Rules*)

Para evitar roturas de stock sin depender de revisiones manuales constantes, Odoo permite fijar reglas de punto de pedido automático (`stock.warehouse.orderpoint`):

Acceso: **Inventario → Operaciones → Reposición** (o desde el Smart Button de la ficha del producto).

Parámetros fundamentales de la regla:

- **Cantidad mínima (Punto de pedido):** Umbral inferior de seguridad. Si el stock pronosticado cae por debajo de este valor, el sistema dispara automáticamente la orden de abastecimiento.
- **Cantidad máxima:** Límite superior objetivo que se desea tener almacenado tras la recepción.
- **Cantidad múltiple:** Fuerza a pedir en múltiplos de empaquetado (ej. cajas de 12 unidades).
- **Disparador (*Trigger*):**
    - **Automático:** El planificador de Odoo revisa el inventario y genera el pedido de compra en borrador inmediatamente al romperse el umbral.
    - **Manual:** Sugiere las reposiciones en el panel de **Operaciones** → **Reposición**, requiriendo confirmación del responsable antes de emitir la compra. ![Reglas de Reabastecimiento de Stock](assets/images/14_reglas_reabastecimiento.png "Vista general de las reglas de reabastecimiento")
