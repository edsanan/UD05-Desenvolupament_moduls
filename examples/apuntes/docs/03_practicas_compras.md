# Práctica 03: Compras, Tarifas de Proveedor y Aprovisionamiento Integrado

---

## Contexto de la Empresa: "Velociraptor Bikes & Sport"

Tras definir nuestro catálogo base y la estructura de inventario en el bloque anterior, la dirección comercial necesita gestionar de forma profesional las compras y relaciones con los fabricantes y distribuidores de material ciclista.

En esta práctica aprenderás a:

- Dar de alta proveedores y registrar condiciones comerciales manuales (códigos de proveedor, precios, descuentos y plazos de entrega).
- Exportar la información existente en un formato compatible para edición masiva en hoja de cálculo.
- Realizar operaciones combinadas de actualización (*update*) de tarifas e inserción (*insert*) de nuevos proveedores controlando los identificadores externos (`id` y `partner_id/id`).
- Conectar las roturas de stock y reglas de punto de pedido con el módulo de Compras para emitir órdenes de reabastecimiento automáticas y recepcionarlas en almacén.

---

## Práctica 1: Alta de Proveedores y Condiciones Comerciales Manuales

### 1.1. Registro de Proveedores en el Sistema

Accede a **Compras → Pedidos → Proveedores** (o mediante la aplicación **Contactos**) y crea dos nuevos proveedores comerciales con los siguientes datos:

1. **Proveedor 1:**
    - Nombre de la empresa: `Bicicletas del Levante S.L.`
    - Tipo: Empresa
    - Ciudad: `Valencia`
    - Correo electrónico: `pedidos@biclevante.es`

2. **Proveedor 2:**
    - Nombre de la empresa: `Iberian Bike Components S.A.`
    - Tipo: Empresa
    - Ciudad: `Alicante`
    - Correo electrónico: `comercial@iberianbike.es`

- **Cómo verificar:** En la vista Kanban o lista de **Proveedores**, comprueba que ambos contactos aparecen correctamente registrados y filtrados bajo la etiqueta comercial de proveedor.

### 1.2. Asignación Manual de Tarifas en la Ficha de Producto

Navega a **Inventario → Productos → Productos** y abre la ficha de la **Bomba de pie para taller PRO** (creada en la práctica anterior).

1. Accede a la pestaña **Compra**.
2. En la tabla de proveedores, pulsa en **Agregar una línea** y registra la siguiente oferta:
    - **Proveedor:** `Bicicletas del Levante S.L.`
    - **Código de producto del proveedor:** `BL-BOM-90`
    - **Cantidad:** `1,00`
    - **Precio:** `14,00 €`
    - **Descuento (%):** `0,00`
    - **Plazo de entrega:** `3 días`
3. Agrega una segunda línea para el mismo proveedor que premie las compras por volumen:
    - **Proveedor:** `Bicicletas del Levante S.L.`
    - **Código de producto del proveedor:** `BL-BOM-90`
    - **Cantidad:** `10,00`
    - **Precio:** `14,00 €`
    - **Descuento (%):** `15,00`
    - **Plazo de entrega:** `3 días`
4. Agrega un proveedor alternativo en una tercera línea:
    - **Proveedor:** `Iberian Bike Components S.A.`
    - **Código de producto del proveedor:** `IBC-AIR-PUMP`
    - **Cantidad:** `1,00`
    - **Precio:** `13,50 €`
    - **Descuento (%):** `0,00`
    - **Plazo de entrega:** `7 días`

- **Cómo verificar:** Guarda la ficha del producto y comprueba que la pestaña Compra muestra las tres reglas. Observa que el primer proveedor de la lista (`Bicicletas del Levante S.L.`) tiene preferencia si no se altera el orden de las líneas.

---

## Práctica 2: Exportación Masiva de Tarifas de Proveedor

Para gestionar catálogos amplios, realizaremos una exportación estructurada del modelo `product.supplierinfo`.

1. Accede a **Compras → Configuración → Listas de precios de proveedor**.
2. Observa las líneas que representan los precios que acabas de configurar para la bomba de taller.
3. Selecciona todas las filas activando la casilla de verificación superior izquierda de la tabla.
4. Pulsa en el menú **Acción** (icono de engranaje) → **Exportar**.
5. En la ventana modal de exportación:
    - Marca obligatoriamente la casilla: **"Quiero actualizar datos (exportación compatible con importación)"**.
    - Formato de exportación: **XLSX**.
    - Selecciona y añade al panel derecho exactamente estos campos:
        - `ID externo` (`id`)
        - `Proveedor / ID externo` (`partner_id/id`)
        - `Proveedor` (`partner_id`)
        - `Plantilla de producto` (`product_tmpl_id`)
        - `Código de producto del proveedor` (`product_code`)
        - `Cantidad` (`min_qty`)
        - `Precio` (`price`)
        - `Descuento (%)` (`discount`)
        - `Plazo de entrega` (`delay`)
        - `Compañía` (`company_id`)
6. Pulsa en el botón **Exportar** y guarda el archivo en tu equipo como `tarifas_proveedores_velociraptor.xlsx`.

- **Cómo verificar:** Abre el archivo descargado con LibreOffice Calc o tu hoja de cálculo habitual. Comprueba que la primera columna `id` contiene valores de identificación generados por Odoo (con el prefijo `__export__.product_supplierinfo_...`).

---

## Práctica 3: Modificación Masiva (UPDATE) y Nueva Inserción (INSERT)

En esta práctica utilizaremos la misma hoja de cálculo para actualizar un precio pactado e incorporar las tarifas de un nuevo producto sin usar la interfaz de Odoo.

### 3.1. Obtención del ID Externo del Proveedor

Para poder asociar un proveedor nuevo en una fila en blanco, necesitamos conocer su identificador de base de datos (`partner_id/id`):

1. En Odoo, con el **Modo Desarrollador** activo, entra en **Compras → Pedidos → Proveedores**.
2. Abre la ficha de `Iberian Bike Components S.A.`.
3. Haz clic en el icono del escarabajo en la barra superior y selecciona **Ver metadatos** (*View Metadata*).
4. Copia el valor del campo **ID XML** (por ejemplo, `base.res_partner_XX` o `__export__.res_partner_...`).

### 3.2. Edición de la Hoja de Cálculo

Abre el archivo `tarifas_proveedores_velociraptor.xlsx` y realiza los siguientes cambios:

1. **Modificación de registro existente (UPDATE):**
    - Localiza la fila de `Bicicletas del Levante S.L.` para la cantidad mínima `10,00` de la bomba de taller.
    - Cambia el **Descuento (%)** de `15,00` a `20,00`.
    - **Mantén intacto** el contenido de la columna `id` de esa fila.

2. **Inserción de un nuevo registro (INSERT):**
    - Añade una nueva fila al final de la tabla para registrar el suministro del `Maillot Técnico Verano Aero`.
    - **Columna `id`:** Déjala **completamente vacía**.
    - **Columna `partner_id/id`:** Pega el ID XML de `Iberian Bike Components S.A.` obtenido en el paso anterior.
    - **Columna `partner_id`:** Escribe `Iberian Bike Components S.A.` (solo como referencia).
    - **Columna `product_tmpl_id`:** Escribe el nombre exacto de la plantilla: `Maillot Técnico Verano Aero`.
    - **Columna `product_code`:** `IBC-MAI-SUMMER`.
    - **Columna `min_qty`:** `5,00`.
    - **Columna `price`:** `18,50`.
    - **Columna `discount`:** `0,00`.
    - **Columna `delay`:** `5`.
    - **Columna `company_id`:** Copia el mismo nombre de compañía que tienen las filas superiores.
3. Guarda el archivo modificado.

- **Cómo verificar:** Revisa que la fila nueva carezca estrictamente de valor en la celda de la columna `id`, mientras que las filas originales conservan sus claves primarias intactas.

---

## Práctica 4: Importación y Control de Integridad Relacional

1. Vuelve a **Compras → Configuración → Listas de precios de proveedor**.
2. Haz clic en el botón de engranaje → **Importar registros** (o botón **Subir archivo**).
3. Selecciona tu archivo modificado `tarifas_proveedores_velociraptor.xlsx`.
4. **Configuración de Mapeo:**
    - Localiza la columna correspondiente a `partner_id` (nombre legible).
    - En su selector de campo, cámbialo a **"Para importar, seleccione un campo..."** (descartar columna), garantizando que el sistema utilice exclusivamente `partner_id/id` para vincular el contacto.
5. Haz clic en el botón superior **Probar** (*Test*).
6. Si el resultado es el mensaje **"Todo parece correcto"**, pulsa en **Importar**.

- **Cómo verificar:**
    - Ve a la ficha de la **Bomba de pie para taller PRO** (pestaña Compra) y comprueba que el descuento por 10 unidades se ha actualizado automáticamente al **20%**.
    - Ve a la ficha del **Maillot Técnico Verano Aero** (pestaña Compra) y comprueba que ahora figura `Iberian Bike Components S.A.` con precio de 18,50 € para pedidos mínimos de 5 unidades.

---

## Práctica 5: Flujo Completo de Reposición (Inventario → Compras → Recepción)

En este ejercicio provocaremos una necesidad de aprovisionamiento basada en reglas de inventario y completaremos todo el ciclo administrativo y físico.

### 5.1. Parametrización de la Ruta y Regla de Stock

1. Abre la ficha de la **Bomba de pie para taller PRO**:
    - Pestaña **Inventario**: Asegúrate de que en el bloque **Rutas** está marcada la opción **Comprar**.
    - Pestaña **Compra**: Asegúrate de que `Bicicletas del Levante S.L.` está en primera posición.
2. Pulsa en el botón inteligente **Reglas de reabastecimiento** de la ficha:
    - Comprueba que la regla tiene: Cantidad mínima = `5,00` y Cantidad máxima = `20,00`.
    - Fija el **Disparador** en modo **Manual**.

### 5.2. Simulación de Rotura y Disparo de la Compra

1. Modifica manualmente el stock real de la bomba mediante el botón **Actualizar la cantidad**, fijándolo en `2 Unidades` (por debajo del límite mínimo de 5).
2. Dirígete a **Inventario → Operaciones → Reposición**.
3. Localiza la fila de la *Bomba de pie para taller PRO*:
    - Comprueba que Odoo sugiere pedir `18 Unidades` para alcanzar el stock máximo de 20.
    - Observa que el proveedor asignado es `Bicicletas del Levante S.L.`.
4. Haz clic en el botón **Pedir una vez** (*Order Once*).

- **Cómo verificar:** Navega a **Compras → Pedidos → Solicitudes de presupuesto**. Debe aparecer una nueva solicitud (con numeración tipo `P0000X`) a nombre de `Bicicletas del Levante S.L.`. Al abrirla, comprueba que la línea incluye 18 bombas de taller, con un precio unitario de 14,00 € y el descuento del 20% aplicado automáticamente al haber superado el tramo de 10 unidades.

### 5.3. Validación del Pedido y Recepción en Almacén

1. En la Solicitud de Presupuesto, haz clic en **Confirmar pedido**. El documento pasa a estado **Pedido de compra**.
2. Observa que en la cabecera superior derecha aparece el botón inteligente **1 Recepción** (*1 Receipt*).
3. Haz clic en dicho botón (o accede desde **Inventario → Operaciones → Recepciones** buscando el albarán en estado *Listo*).
4. El albarán `WH/IN/XXXXX` muestra una demanda de 18 unidades.
5. Pulsa en el botón **Validar** para dar entrada física a la mercancía.

- **Cómo verificar:** 
    - Vuelve a la ficha de la **Bomba de pie para taller PRO** en Inventario.
    - Comprueba que el **Stock real** ha pasado inmediatamente de `2,00` a `20,00 Unidades`.
    - En **Inventario → Informes → Stock**, comprueba que no existen alertas de reposición pendientes para este artículo.