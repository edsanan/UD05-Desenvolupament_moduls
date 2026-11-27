# Práctica 05: Tarifas y Estrategias de Precios en Ventas

---

## Contexto Operativo: "Velociraptor Bikes & Sport"

El departamento comercial de nuestra distribuidora necesita aplicar diferentes acuerdos de precios según el perfil del comprador:
- Precios especiales fijos para federaciones y clubes ciclistas.
- Descuentos comerciales transparentes (precio público tachado + porcentaje de descuento visible) para tiendas colaboradoras.
- Descuentos por volumen escalonados por categoría de producto.
- Reglas dinámicas automáticas basadas en el coste con margen comercial garantizado y redondeos psicológicos.

---

## Práctica 1: Activación del Motor de Tarifas y Descuentos en Odoo 18

En Odoo 18, el motor de cálculo de precios se activa de forma global y unificada sin necesidad de elegir entre modos simples o avanzados en los ajustes.

1. Accede a **Ventas → Configuración → Ajustes** (o **Ajustes → Ventas**).
2. En el bloque **Precio**, marca las siguientes casillas:
   - **Descuentos:** Permite reflejar deducciones porcentuales explícitas en las líneas de pedido.
   - **Listas de precios:** Habilita la creación de tarifas y reglas de cálculo.
3. Pulsa el botón **Guardar** en la barra superior.

- **Cómo verificar:** Navega a **Ventas → Productos** y comprueba que en el menú desplegable aparece la opción **Listas de precios**.

---

## Práctica 2: Tarifa con Precios Fijos y Escalados por Volumen

Crearemos una tarifa orientada a clubes ciclistas donde se pactan precios netos cerrados para productos específicos, premiando la compra en volumen.

1. Navega a **Ventas → Productos → Listas de precios** y haz clic en **Nuevo**.
2. Completa la cabecera:
   - **Nombre de la lista de precios:** `Tarifa Clubes y Federaciones`
   - **Moneda:** `EUR`
   - *(El campo Grupos de países se deja vacío para que aplique sin restricción geográfica)*.
3. En la tabla **Reglas de precio**, haz clic en **Añadir una línea** para registrar las siguientes condiciones:

### Regla A: Precio fijo unitario para consumible
- **Cálculo del precio:** `Precio fijo`
- **Precio fijo:** `24,00 €`
- **Aplicar a:** `Producto`
- **Producto:** `Bomba de pie para taller PRO`
- **Cantidad mín.:** `1,00`
- Haz clic en **Guardar y nuevo**.

### Regla B: Descuento por volumen en variante de alta gama
- **Cálculo del precio:** `Precio fijo`
- **Precio fijo:** `140,00 €` (precio estándar de catálogo: 169,00 €)
- **Aplicar a:** `Variante de producto`
- **Variante de producto:** `Casco Ruta Enduro Carbon (L, Rojo Flúor)`
- **Cantidad mín.:** `1,00`
- Haz clic en **Guardar y nuevo**.

### Regla C: Tramo de mayor volumen para la misma variante
- **Cálculo del precio:** `Precio fijo`
- **Precio fijo:** `125,00 €`
- **Aplicar a:** `Variante de producto`
- **Variante de producto:** `Casco Ruta Enduro Carbon (L, Rojo Flúor)`
- **Cantidad mín.:** `5,00`
- Haz clic en **Guardar y cerrar**.

4. Guarda la lista de precios.

- **Cómo verificar:** En la lista de reglas de la tarifa deben constar las 3 líneas, mostrando claramente que para el casco existen dos precios distintos según si se adquieren menos de 5 unidades o a partir de 5 unidades.

---

## Práctica 3: Tarifa con Descuento Transparente y Comparativa de Comportamiento

Configuraremos una tarifa para tiendas asociadas donde no se aplica un precio cerrado, sino un descuento explícito indexado al catálogo general.

1. Navega a **Ventas → Productos → Listas de precios** y pulsa en **Nuevo**.
2. **Nombre de la lista:** `Tarifa Tiendas Amigas (Descuento Visible)`
3. **Moneda:** `EUR`
4. En **Reglas de precio**, haz clic en **Añadir una línea**:
   - **Cálculo del precio:** Selecciona la opción **Descuento**.
   - **Descuento:** `20,00` %
   - **Aplicar a:** `Producto`
   - **Producto:** `Bomba de pie para taller PRO`
   - **Cantidad mín.:** `1,00`
5. Haz clic en **Guardar y cerrar**, y guarda la lista de precios.

### Asignación de Tarifas a Clientes

1. Abre el contacto `Club Ciclista Mariola Riders` desde **Ventas → Pedidos → Clientes**:
   - Pestaña **Ventas y compras** → En el campo **Lista de precios**, selecciona `Tarifa Clubes y Federaciones`.
   - Guarda el contacto.
2. Crea un nuevo contacto de tipo **Compañía** para una tienda colaboradora:
   - **Nombre:** `Bicicletas Comarcales S.L.`
   - Pestaña **Ventas y compras** → En el campo **Lista de precios**, asigna `Tarifa Tiendas Amigas (Descuento Visible)`.
   - Guarda el contacto.

### Prueba Comparativa en Presupuestos

1. **Presupuesto A (Precio fijo pactado):**
   - Ve a **Ventas → Pedidos → Presupuestos → Nuevo**.
   - **Cliente:** `Club Ciclista Mariola Riders` (comprueba que carga automáticamente la lista *Tarifa Clubes y Federaciones*).
   - Añade una línea con `1,00` unidad de `Bomba de pie para taller PRO`.
   - **Resultado observable:** La columna **Precio unitario** muestra directamente `24,00 €` y la columna **Desc.%** permanece vacía o en `0,00 %`.

2. **Presupuesto B (Descuento porcentual visible):**
   - Ve a **Ventas → Pedidos → Presupuestos → Nuevo**.
   - **Cliente:** `Bicicletas Comarcales S.L.` (comprueba que carga la lista *Tarifa Tiendas Amigas (Descuento Visible)*).
   - Añade una línea con `1,00` unidad de `Bomba de pie para taller PRO`.
   - **Resultado observable:** La columna **Precio unitario** mantiene el precio de catálogo de `29,90 €`, la columna **Desc.%** muestra automáticamente un `20,00 %` y el subtotal de la línea refleja `23,92 €` (+ IVA).

---

## Práctica 4: Reglas Avanzadas por Categoría de Producto

Definiremos una campaña comercial temporal aplicable a toda una familia de productos cuando el cliente realiza un pedido mínimo de equipamiento.

1. Ve a **Ventas → Productos → Listas de precios** y abre la tarifa `Tarifa Clubes y Federaciones`.
2. En la pestaña **Reglas de precio**, pulsa en **Añadir una línea**:
   - **Cálculo del precio:** `Descuento`
   - **Descuento:** `15,00` %
   - **Aplicar a:** `Categoría de producto`
   - **Categoría de producto:** Selecciona la categoría donde se ubiquen los maillots y ropa técnica (ej. `All / Ropa y Equipamiento` o la categoría correspondiente del catálogo).
   - **Cantidad mín.:** `10,00`
3. Guarda la regla y la lista de precios.

### Comprobación del Umbral Mínimo:

1. Crea un presupuesto para `Club Ciclista Mariola Riders`.
2. Añade `4` unidades del `Maillot Técnico Verano Aero`:
   - Observa que no se aplica descuento (`Desc.%` en 0) al no alcanzar el umbral de 10 unidades.
3. Cambia la cantidad de la línea a `10` unidades:
   - Comprueba que de forma inmediata Odoo aplica el `15,00 %` en la columna de descuento a toda la línea.
   - si no ves que se aplica dicho descuento, ¿podrías decir a qué se debe?

---

## Práctica 5: Fórmulas Dinámicas Basadas en Coste (Cost-Plus) con Redondeo

Configuraremos una regla automática para componentes de taller que asegure un margen bruto sobre el precio de compra del proveedor, aplicando un redondeo a múltiplos limpios de 50 céntimos.

1. En **Ventas → Productos → Listas de precios**, crea una nueva lista llamada `Tarifa Taller y Recambios`.
2. Pulsa en **Añadir una línea** en las reglas de precio:
   - **Cálculo del precio:** Selecciona la opción **Fórmula**.
   - **Basado en:** `Coste`
   - **Margen:** `35,00` % 
   - **Tarifa adicional:** `0,00 €`.
   - **Método de redondeo:** `0,50` *(obliga a que el precio final resultante termine en .00 o .50)*.
   - **Márgenes:** Margen mínimo `0,00 €` / Margen máximo `0,00 €`.
   - **Aplicar a:** `Todos los productos`.
3. Guarda la regla y la tarifa.

- **Cómo verificar:**
  - Crea un presupuesto con esta tarifa y selecciona un artículo con coste registrado (por ejemplo, un artículo con coste de 10,00 €).
  - 10,00 € con un recargo del 35% resulta en 13,50 €. Al aplicar el redondeo a 0,50, el precio unitario se fija limpiamente en `13,50 €`.
