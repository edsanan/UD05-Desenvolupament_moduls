# Prácticas de Taller: Inventario y Gestión de Stock

---

## 1. Contexto Empresarial: Velociraptor Bikes & Sport

### 1.1. Perfil del Negocio

**Velociraptor Bikes & Sport** es una empresa dedicada a la distribución minorista y mayorista de material de ciclismo, componentes técnicos y servicios de taller. 

La empresa opera con un almacén centralizado donde conviven diferentes tipologías de artículos:

- Accesorios físicos individuales con control de stock estricto.
- Materiales fungibles utilizados en reparaciones sobre los que no se desea registrar inventario continuo.
- Servicios técnicos de mano de obra en taller.
- Ropa deportiva y equipamiento que varían según la talla del ciclista.
- Componentes de seguridad de alta gama donde confluyen medidas ergonómicas y variantes de color.

En este bloque de prácticas se configurará la base del catálogo, la taxonomía de categorías, la combinatoria de variantes, el recuento físico inicial y la parametrización de umbrales automáticos de seguridad.

---

## 2. Práctica 1: Estructura de Categorías y Estrategias Logísticas

### 2.1. Objetivo

Diseñar la jerarquía taxonómica del catálogo de productos y definir las estrategias de salida de almacén asociadas a cada familia.

### 2.2. Instrucciones de Trabajo

1. Accede al menú **Inventario** → **Configuración** → **Categorías de producto**.
2. Pulsa en el botón **Nuevo** y crea la categoría principal:

    - **Nombre de la categoría:** `Ciclismo`
    - **Categoría padre:** `All`

3. Crea sucesivamente las siguientes subcategorías dependientes de `All / Ciclismo`:

    - **Subcategoría 1: Equipamiento**
        - **Nombre:** `Equipamiento`
        - **Categoría padre:** `All / Ciclismo`
        - **Forzar estrategia de salida:** `First In First Out (FIFO)`
        - **Método de coste:** `Precio estándar`

    - **Subcategoría 2: Componentes y Taller**
        - **Nombre:** `Componentes y Taller`
        - **Categoría padre:** `All / Ciclismo`
        - **Forzar estrategia de salida:** `First In First Out (FIFO)`

    - **Subcategoría 3: Accesorios**
        - **Nombre:** `Accesorios`
        - **Categoría padre:** `All / Ciclismo`

### 2.3. Verificación de la Práctica

- Abre la vista de lista de **Categorías de producto**.
- Comprueba que la columna de nombre refleja la relación de herencia con la notación jerárquica: `All / Ciclismo / Equipamiento`, `All / Ciclismo / Componentes y Taller` y `All / Ciclismo / Accesorios`.

---

## 3. Práctica 2: Tipología de Productos (Almacenable, Consumible y Servicio)

### 3.1. Objetivo

Crear productos sin variantes identificando el comportamiento de cada uno de los tipos de artículo disponibles en Odoo 18.

### 3.2. Instrucciones de Trabajo

1. Accede a **Inventario** → **Productos** → **Productos** y pulsa **Nuevo** para dar de alta los siguientes registros:

    - **Artículo A (Producto Almacenable):**
        - **Nombre del producto:** `Bomba de pie para taller PRO`
        - **Puede ser vendido:** Activado
        - **Puede ser comprado:** Activado
        - **Tipo de producto:** `Producto almacenable`
        - **Categoría de producto:** `All / Ciclismo / Accesorios`
        - **Precio de venta:** `29,90 €` (Impuesto de cliente: 21% IVA)
        - **Coste:** `14,00 €`
        - **Etiquetas de la plantilla:** Escribe y crea las etiquetas `Taller` y `Accesorios`

    - **Artículo B (Producto Consumible):**
        - **Nombre del producto:** `Aceite lubricante para cadenas 100ml`
        - **Puede ser vendido:** Activado
        - **Puede ser comprado:** Activado
        - **Tipo de producto:** `Consumible`
        - **Categoría de producto:** `All / Ciclismo / Componentes y Taller`
        - **Precio de venta:** `7,50 €` (Impuesto de cliente: 21% IVA)
        - **Coste:** `3,00 €`
        - **Etiquetas de la plantilla:** `Consumible`, `Taller`

    - **Artículo C (Servicio):**
        - **Nombre del producto:** `Mano de obra: Ajuste y centrado de ruedas`
        - **Puede ser vendido:** Activado
        - **Puede ser comprado:** Desactivado
        - **Tipo de producto:** `Servicio`
        - **Categoría de producto:** `All / Ciclismo / Componentes y Taller`
        - **Precio de venta:** `25,00 €` (Impuesto de cliente: 21% IVA)
        - **Coste:** `0,00 €`

### 3.3. Verificación de la Práctica

- Observa la parte superior de la ficha de la `Bomba de pie para taller PRO`: verifica que aparecen los botones inteligentes (**Smart Buttons**) de **Stock real**, **Pronosticado** y **Reglas de reabastecimiento**.
- Entra en la ficha del `Aceite lubricante` y en la de `Mano de obra`: comprueba que el sistema no muestra indicadores de stock físico almacenado ni opciones de recuento de existencias.

---

## 4. Práctica 3: Variantes con 1 Dimensión (Atributo Talla)

### 4.1. Objetivo

Definir un atributo simple de una sola dimensión con incrementos de precio y generar variantes con referencias técnicas personalizadas.

### 4.2. Instrucciones de Trabajo

1. **Definición del Atributo Talla:**
    - Ve a **Inventario** → **Configuración** → **Atributos** y pulsa **Nuevo**.
    - **Nombre del atributo:** `Talla Maillot`
    - **Tipo de pantalla:** `Píldoras`
    - **Modo de creación de variantes:** `Instantáneamente`
    - En la tabla **Valores de atributo**, añade las siguientes líneas:

        - Valor `S` → Precio adicional: `0,00 €`
        - Valor `M` → Precio adicional: `0,00 €`
        - Valor `L` → Precio adicional: `0,00 €`
        - Valor `XL` → Precio adicional: `3,00 €`

    - Guarda el atributo.

2. **Creación de la Plantilla de Producto:**
    - Dirígete a **Inventario** → **Productos** → **Productos** y pulsa **Nuevo**.
    - **Nombre del producto:** `Maillot Técnico Verano Aero`
    - **Tipo de producto:** `Producto almacenable`
    - **Categoría de producto:** `All / Ciclismo / Equipamiento`
    - **Precio de venta:** `45,00 €` (IVA 21%)
    - **Coste:** `20,00 €`
    - **Etiquetas de la plantilla:** `Textil`, `Verano`
    - Ve a la pestaña **Atributos y variantes**, haz clic en **Agregar una línea**, selecciona `Talla Maillot` y añade los valores `S`, `M`, `L`, `XL`.
    - Guarda la ficha del producto.

3. **Codificación Técnica de las Variantes:**
    - Haz clic en el botón inteligente **Variantes** que aparece en la cabecera (debe indicar el número 4).
    - Accede individualmente a cada variante y establece su **Referencia interna**:

        - Variante `S`: `MAI-AERO-S`
        - Variante `M`: `MAI-AERO-M`
        - Variante `L`: `MAI-AERO-L`
        - Variante `XL`: `MAI-AERO-XL`

### 4.3. Verificación de la Práctica

- Entra en la ficha individual de la variante con referencia `MAI-AERO-XL`.
- Comprueba que en el apartado **Precio** se indica automáticamente un valor de venta de `48,00 €` (calculado a partir de los `45,00 €` de la plantilla base más los `3,00 €` de sobrecoste del atributo).

---

## 5. Práctica 4: Variantes con 2 Dimensiones (Talla y Color)

### 5.1. Objetivo

Parametrizar un producto de seguridad con matriz de variantes combinada (N x M), utilizando selectores visuales de color y códigos de identificación específicos.

### 5.2. Instrucciones de Trabajo

1. **Creación de Atributos:**
    - Crea el atributo `Talla Casco`:
        - **Tipo de pantalla:** `Radio`
        - **Modo de creación:** `Instantáneamente`
        - **Valores:** `M (54-58cm)` y `L (58-62cm)` (ambos con precio adicional `0,00 €`).
    - Crea el atributo `Color Casco`:
        - **Tipo de pantalla:** `Color`
        - **Modo de creación:** `Instantáneamente`
        - **Valores:**
            - `Negro Mate` → Código HTML: `#000000`, Precio adicional: `0,00 €`
            - `Blanco Brillo` → Código HTML: `#FFFFFF`, Precio adicional: `0,00 €`
            - `Rojo Flúor` → Código HTML: `#FF0000`, Precio adicional: `5,00 €`

2. **Creación de la Plantilla:**
    - **Nombre del producto:** `Casco Ruta Enduro Carbon`
    - **Tipo de producto:** `Producto almacenable`
    - **Categoría de producto:** `All / Ciclismo / Equipamiento`
    - **Precio de venta:** `89,00 €`
    - **Coste:** `42,00 €`
    - **Etiquetas de la plantilla:** `Seguridad`, `Carbono`
    - En la pestaña **Atributos y variantes**, asigna los dos atributos creados (`Talla Casco` y `Color Casco`) con todos sus valores.
    - Guarda la plantilla.

3. **Asignación de Referencias Internas:**
    - Accede al listado de variantes mediante el botón inteligente superior.
    - Edita cada una de las 6 variantes creadas asignando su referencia correspondiente:

        - Talla M / Negro Mate → `CAS-END-M-NEG`
        - Talla M / Blanco Brillo → `CAS-END-M-BLA`
        - Talla M / Rojo Flúor → `CAS-END-M-ROJ`
        - Talla L / Negro Mate → `CAS-END-L-NEG`
        - Talla L / Blanco Brillo → `CAS-END-L-BLA`
        - Talla L / Rojo Flúor → `CAS-END-L-ROJ`

### 5.3. Verificación de la Práctica

- Comprueba que el contador de la plantilla indica exactamente `6 Variantes`.
- Revisa que las dos variantes que contienen el valor `Rojo Flúor` muestran un precio de venta final de `94,00 €` (`89,00 €` base + `5,00 €` del color).

---

## 6. Práctica 5: Entrada Inicial de Stock y Auditoría

### 6.1. Objetivo

Realizar la carga del recuento físico inicial de mercancías en almacén mediante ajustes directos y explotar los informes de inventario.

### 6.2. Instrucciones de Trabajo

1. **Ajuste de Stock Inicial (Sin pasar por Compras):**
    - Entra en la ficha de la `Bomba de pie para taller PRO` y pulsa sobre **Actualizar la cantidad**:
        - Establece la **Cantidad contada** en `15,00 Unidades` y pulsa **Aplicar**.
    - Accede a **Inventario** → **Productos** → **Variantes de producto**, busca las variantes del `Maillot Técnico Verano Aero` y actualiza el stock de cada una:
        - `MAI-AERO-S`: `5,00 Unidades`
        - `MAI-AERO-M`: `10,00 Unidades`
        - `MAI-AERO-L`: `8,00 Unidades`
        - `MAI-AERO-XL`: `4,00 Unidades`
    - En las variantes del `Casco Ruta Enduro Carbon`, ajusta el stock únicamente de dos combinaciones:
        - `CAS-END-M-NEG`: `6,00 Unidades`
        - `CAS-END-L-ROJ`: `2,00 Unidades`
        - *(El resto de combinaciones de cascos deben permanecer con 0 unidades).*

2. **Auditoría e Informes de Stock:**
    - Navega a **Inventario** → **Informes** → **Stock**.
    - En el panel de filtros laterales, haz clic sobre la categoría `All / Ciclismo / Equipamiento`.
    - En el cuadro de búsqueda superior, introduce la etiqueta `Textil` y pulsa Enter.

### 6.3. Verificación de la Práctica

- Al filtrar por `Textil`, la tabla debe mostrar únicamente las 4 variantes del maillot, sumando un total consolidado de exactamente `27,00 Unidades` en stock real.
- Elimina el filtro de etiqueta y comprueba que la columna **Valor total** calcula el valor económico exacto de cada línea (resultado de multiplicar las unidades físicas por su coste registrado).

---

## 7. Práctica 6: Reglas de Reabastecimiento Automático

### 7.1. Objetivo

Configurar umbrales mínimos y máximos de aprovisionamiento para detectar roturas de existencias y comprobar la generación de propuestas de abastecimiento.

### 7.2. Instrucciones de Trabajo

1. Accede a **Inventario → Operaciones → Reposición** y pulsa **Nuevo** para definir las siguientes directivas:

| Producto / Variante | Stock Real Inicial | Cantidad Mínima | Cantidad Máxima | Cantidad Múltiple | Cantidad a Pedir sugerida |
|:--- |:--- |:--- |:--- |:--- |:--- |
| **Bomba de pie para taller PRO** | 15,00 | 5,00 | 20,00 | 1,00 | `0,00` (Stock suficiente) |
| **Maillot Técnico Verano Aero (Talla M)** | 10,00 | 5,00 | 15,00 | 1,00 | `0,00` (Stock suficiente) |
| **Casco Ruta Enduro Carbon (L, Rojo Flúor)** | 2,00 | 3,00 | 10,00 | 1,00 | **8,00** (Rotura de stock) |

2. Ve al menú **Inventario** → **Operaciones** → **Reposición**.

### 7.3. Verificación de la Práctica

- Analiza el estado del *Casco Ruta Enduro Carbon (L, Rojo Flúor)*:
    - En la práctica anterior se le asignó un stock real de `2,00 Unidades`.
    - Al haber fijado un umbral mínimo de seguridad de `3,00 Unidades`, el sistema detecta que el artículo se encuentra bajo mínimos.
- En la pantalla de **Reposición**, verifica que aparece una línea para esta variante donde Odoo sugiere reponer automáticamente `8,00 Unidades` para alcanzar el stock objetivo de `10,00 Unidades`.
- En cambio, la *Bomba de pie* (15 uds.) y el *Maillot M* (10 uds.) se encuentran por encima de sus mínimos respectivos, por lo que no requieren aprovisionamiento.
