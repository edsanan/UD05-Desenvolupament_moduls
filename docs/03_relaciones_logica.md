# Bloque 3: Relaciones ORM y Lógica de Negocio (Odoo 18)

---

## 1. Escenario y Objetivo de Negocio

En los bloques anteriores modelamos el libro como una entidad aislada. Sin embargo, en cualquier sistema de gestión empresarial real la información nunca vive en silos independientes. En Odoo, las relaciones siempre se nombran desde la perspectiva del modelo actual (`library.book`) hacia el modelo con el que se relaciona:

- **Muchos libros pertenecen a una única editorial (`Many2one`):** Múltiples registros de libros comparten la misma editorial mediante una clave foránea (`publisher_id`).
- **Múltiples libros pueden ser escritos por múltiples autores (`Many2many`):** Un libro puede tener varios coautores y un autor puede haber escrito diversas obras del catálogo (`author_ids`), requiriendo una tabla intermedia.
- **Un mismo libro desglosa sus existencias en varias tiendas (`One2many`):** Para saber cuántos ejemplares hay en cada sucursal física, un único libro se vincula con múltiples registros del modelo intermedio de inventario (`stock_line_ids`).
- **Varios clientes compran libros mediante pedidos de venta:** Un cliente realiza muchos pedidos (`Many2one` en el pedido), y cada pedido se compone de múltiples líneas de venta (`One2many`).

Además de almacenar relaciones, un ERP debe ejecutar **lógica de negocio automática**:

1. **Campos Calculados (`@api.depends`):** Determinar márgenes comerciales, stock global acumulado y subtotales de pedidos sin que el usuario tenga que hacer cuentas a mano.
2. **Disparadores Reactivos (`@api.onchange`):** Rellenar automáticamente precios y advertir al dependiente si un libro está agotado al agregarlo a un pedido.
3. **Flujos de Estado y Botones de Acción:** Guiar el ciclo de vida de los pedidos (*Borrador → Confirmado → Facturado*), descontando automáticamente el stock físico de la tienda seleccionada al confirmar la venta.
4. **Integridad de Datos:** Impedir incoherencias mediante restricciones a nivel de base de datos (**SQL Constraints**) y validaciones de negocio en Python (**`@api.constrains`**).

```mermaid
erDiagram
    LIBRARY_PUBLISHER ||--o{ LIBRARY_BOOK : "publica (Many2one)"
    LIBRARY_AUTHOR }|--|{ LIBRARY_BOOK : "escribe (Many2many)"
    LIBRARY_BOOK ||--o{ LIBRARY_STORE_STOCK : "stock disponible"
    LIBRARY_STORE ||--o{ LIBRARY_STORE_STOCK : "contiene (One2many)"
    LIBRARY_ORDER ||--|{ LIBRARY_ORDER_LINE : "desglosa en"
    LIBRARY_BOOK ||--o{ LIBRARY_ORDER_LINE : "línea vendida"
    RES_PARTNER ||--o{ LIBRARY_ORDER : "cliente"
    RES_USERS ||--o{ LIBRARY_STORE : "responsable"
```

---

## 2. Mapa de Ficheros del Bloque 3

Estructuramos los nuevos modelos, vistas y secuencias de datos siguiendo la arquitectura modular de Odoo:

```text
code/gestilibro/
├── __manifest__.py                 # Manifiesto actualizado con nuevas vistas y secuencias
├── data/
│   └── library_sequence_data.xml   # Secuencia autonumérica para los pedidos (PED/2026/0001)
├── models/
│   ├── __init__.py                 # Importa todos los modelos
│   ├── library_author.py           # Modelo library.author
│   ├── library_publisher.py        # Modelo library.publisher
│   ├── library_store.py            # Modelos library.store y library.store.stock
│   ├── library_book.py             # Modelo enriquecido con relaciones, compute y botones
│   └── library_order.py            # Modelos library.order y library.order.line
├── security/
│   ├── res_groups.xml              # Grupos existentes (Vendedor y Manager)
│   └── ir.model.access.csv         # Matriz de permisos actualizada para todos los modelos
└── views/
    ├── library_book_views.xml      # Vistas de libros actualizadas con header y notebook
    ├── library_author_views.xml    # Vistas y acción de Autores
    ├── library_publisher_views.xml # Vistas y acción de Editoriales
    ├── library_store_views.xml     # Vistas y acción de Tiendas y Stock
    ├── library_order_views.xml     # Vistas de Pedidos con statusbar y líneas inline
    └── library_menus.xml           # Menús reorganizados (Catálogo, Ventas, Tiendas)
```

---

## 3. Desarrollo Guiado Paso a Paso

---

### Paso 1: Relaciones Many2one y Many2many (Autores y Editoriales)

En el ORM de Odoo existen tres tipos fundamentales de relaciones relacionales:

#### 1. Relación Muchos a Uno (`fields.Many2one`)
Representa una clave foránea clásica en SQL (*Foreign Key*). Muchos registros del modelo actual apuntan a un único registro de otro modelo.

En `library.book`, cada libro pertenece a una única editorial:

```python
publisher_id = fields.Many2one(
    comodel_name='library.publisher',
    string='Editorial',
    ondelete='restrict',
    help='Editorial que publica y distribuye el libro',
)
```

Atributos esenciales de `Many2one`:

- `comodel_name`: Nombre técnico del modelo de destino (`library.publisher`).
- `ondelete`: Política de integridad referencial si se intenta borrar la editorial:
    - `'restrict'` *(Recomendado para datos maestros)*: Bloquea el borrado de la editorial si tiene libros vinculados.
    - `'cascade'`: Borra en cascada los libros (usado habitualmente en líneas de detalle hijas).
    - `'set null'`: Deja el campo vacío (`NULL`).

#### 2. Relación Muchos a Muchos (`fields.Many2many`)
Un registro del modelo A puede estar asociado a múltiples registros del modelo B, y viceversa. Un libro puede tener varios coautores, y un autor escribe muchos libros.

```python
author_ids = fields.Many2many(
    comodel_name='library.author',
    relation='library_book_author_rel',
    column1='book_id',
    column2='author_id',
    string='Autores',
)
```

Odoo crea automáticamente una tabla intermedia en PostgreSQL (denominada `library_book_author_rel` con las columnas `book_id` y `author_id`).

En la vista XML, podemos representar esta relación con el widget de etiquetas:
```xml
<field name="author_ids" widget="many2many_tags" placeholder="Selecciona autores..."/>
```

---

### 🛠️ Ejercicio Guiado 3.1: Configuración de Autores y Editoriales

!!! example "Reto interactivo para el alumno"
    1. Abre Odoo en tu navegador y accede al menú **GestiLibro → Catálogo → Editoriales**.
    2. Crea una editorial llamada *"Editorial Planeta"*, asignándole como país *"España"*.
    3. Accede al menú **Catálogo → Autores** y crea dos autores: *"Carlos Ruiz Zafón"* y *"Eduardo Mendoza"*.
    4. Abre un libro del catálogo y asígnale la editorial y ambos autores en el formulario.

![Relaciones Many2one y Many2many en la ficha del libro](assets/images/ud05_08_relaciones_many2one_many2many.png "Formulario del libro mostrando editorial y autores con etiquetas pastilla")

!!! tip "Captura requerida: `assets/images/ud05_08_relaciones_many2one_many2many.png`"
    **Qué debe mostrar la imagen:** Vista formulario de `library.book` mostrando el desplegable de Editorial y el campo Autores con dos etiquetas de colores añadidas.

---

### Paso 2: Relaciones One2many y el Modelo Intermedio de Stock

La relación `fields.One2many` es la inversa virtual de un `Many2one`. No crea ninguna columna nueva en la base de datos; simplemente le dice al ORM: *"Busca todos los registros del modelo hijo que apunten a mi ID"*.

#### El Caso del Stock Distribuido por Tienda
Una librería con múltiples sucursales físicas no tiene una cantidad única de stock. Cada tienda tiene una cantidad física disponible de cada libro y un umbral de stock mínimo antes de emitir orden de reposición.

Para modelar esto creamos un modelo intermedio: `library.store.stock`:

```python title="code/gestilibro/models/library_store.py"
class LibraryStoreStock(models.Model):
    _name = 'library.store.stock'
    _description = 'Línea de Stock por Tienda'

    store_id = fields.Many2one('library.store', string='Tienda', required=True, ondelete='cascade')
    book_id = fields.Many2one('library.book', string='Libro', required=True, ondelete='cascade')
    quantity = fields.Integer(string='Cantidad Disponible', default=0)
    min_quantity = fields.Integer(string='Stock Mínimo', default=5)
    needs_restock = fields.Boolean(
        string='¿Requiere Reposición?',
        compute='_compute_needs_restock',
        store=True,
    )

    @api.depends('quantity', 'min_quantity')
    def _compute_needs_restock(self):
        for line in self:
            line.needs_restock = line.quantity <= line.min_quantity
```

Y en el modelo `library.book`, declaramos el acceso bidireccional mediante `One2many`:

```python title="code/gestilibro/models/library_book.py"
stock_line_ids = fields.One2many(
    comodel_name='library.store.stock',
    inverse_name='book_id',
    string='Existencias por Tienda',
)
```

#### Vistas Editables en Línea (`editable="bottom"`)
En Odoo 18, para permitir al usuario añadir o editar líneas directamente sobre la tabla sin abrir una ventana emergente (*modal*), añadimos el atributo `editable="bottom"` a la etiqueta `<list>` interna:

```xml
<field name="stock_line_ids">
    <list editable="bottom" decoration-danger="needs_restock">
        <field name="store_id"/>
        <field name="quantity"/>
        <field name="min_quantity"/>
        <field name="needs_restock" widget="boolean_toggle" readonly="1"/>
    </list>
</field>
```

---

### 🛠️ Ejercicio Guiado 3.2: Gestión de Stock Multitienda

!!! example "Reto interactivo para el alumno"
    1. Ve a **GestiLibro → Tiendas y Stock → Tiendas** y da de alta dos tiendas: *"Sucursal Centro"* y *"Sucursal Estación"*.
    2. Entra en el catálogo de libros, abre un libro cualquiera y accede a la pestaña **Stock por Tienda**.
    3. Añade una línea para la *"Sucursal Centro"* con cantidad `2` y stock mínimo `5`.
    4. Comprueba cómo el interruptor *"¿Requiere Reposición?"* se activa automáticamente en verde/rojo gracias a la lógica computada.

![Vista One2many editable inline de existencias por tienda](assets/images/ud05_09_vista_inline_stock_tiendas.png "Tabla editable en línea de existencias por tienda con alerta de reposición")

!!! tip "Captura requerida: `assets/images/ud05_09_vista_inline_stock_tiendas.png`"
    **Qué debe mostrar la imagen:** Pestaña de stock por tienda dentro de un libro mostrando dos tiendas introducidas directamente en la tabla editable.

---

### Paso 3: Campos Calculados y Dependencias (`@api.depends`)

Un campo calculado es un campo cuyo valor se obtiene mediante una función de Python en lugar de escribirse manualmente.

#### Reglas de oro de los métodos `@api.depends`:

1. **Siempre iterar sobre `self`:** En el ORM de Odoo, `self` es un conjunto de registros (*recordset*), nunca un registro individual. El método debe procesar cada registro dentro de un bucle `for record in self:`.
2. **Asignación obligatoria:** Todo registro debe recibir un valor para el campo calculado, incluso en casos vacíos (ej. `0.0` o `False`).
3. **Declarar todas las dependencias:** Si el cálculo depende de campos relacionales, se utiliza la notación de punto (ej. `order_line_ids.price_subtotal`).

#### Persistencia: `store=True` frente a Virtual

- **`store=False` (por defecto):** El campo no se almacena en PostgreSQL. Se recalcula al vuelo cada vez que se lee en pantalla. **Desventaja:** No se puede buscar ni ordenar por él de forma eficiente.
- **`store=True`:** El valor se guarda en una columna física de PostgreSQL. Solo se recalcula cuando alguno de los campos declarados en `@api.depends(...)` sufre una modificación. Permite búsquedas y ordenación inmediata.

#### Ejemplo 1: Rentabilidad Comercial en `library.book`
```python
profit_margin = fields.Float(
    string='Margen (€)',
    compute='_compute_profit_margin',
    digits=(10, 2),
)
profit_margin_percent = fields.Float(
    string='% Margen',
    compute='_compute_profit_margin',
)

@api.depends('list_price', 'cost_price')
def _compute_profit_margin(self):
    for book in self:
        margin = book.list_price - book.cost_price
        book.profit_margin = margin
        if book.list_price > 0:
            book.profit_margin_percent = margin / book.list_price
        else:
            book.profit_margin_percent = 0.0
```

!!! info "Cómo funciona widget='percentage' en Odoo 18"
    El widget `percentage` de Odoo espera recibir una **proporción entre 0 y 1** (por ejemplo, `0.4521`) y se encarga automáticamente de multiplicarla por 100 y formatearla con dos decimales y el símbolo `%` (`45,21%`). Por ese motivo **no debemos multiplicar por `100.0`** en Python ni truncar el campo con `digits=(5, 2)` (ya que perderíamos los decimales tras la multiplicación).

#### Ejemplo 2: Stock Total Acumulado y Total de Pedido
```python
total_stock = fields.Integer(
    string='Stock Total Disponible',
    compute='_compute_total_stock',
    store=True,
)

@api.depends('stock_line_ids.quantity')
def _compute_total_stock(self):
    for book in self:
        book.total_stock = sum(line.quantity for line in book.stock_line_ids)
```

En pedidos de venta (`library.order`), calculamos el importe acumulando las líneas:
```python
amount_total = fields.Float(
    string='Total Pedido (€)',
    compute='_compute_amount_total',
    store=True,
)

@api.depends('order_line_ids.price_subtotal')
def _compute_amount_total(self):
    for order in self:
        order.amount_total = sum(line.price_subtotal for line in order.order_line_ids)
```

---

### Paso 4: Disparadores Reactivos de Interfaz (`@api.onchange`)

Es fundamental no confundir `@api.depends` con `@api.onchange`:

| Característica | `@api.depends` (Cálculo del Backend) | `@api.onchange` (Reactividad del Frontend) |
| :--- | :--- | :--- |
| **Dónde actúa** | En el servidor ORM al guardar o leer. | En el navegador web mientras el usuario interactúa. |
| **Persistencia** | Almacenable en la BD con `store=True`. | **Nunca** se almacena directamente. |
| **Objetivo** | Integridad y cálculo de datos permanente. | Ayudar y guiar al usuario en la pantalla antes de guardar. |
| **Soporte de alertas** | Lanza excepciones (`ValidationError`). | Puede devolver ventanas emergentes no bloqueantes (`warning`). |

En las líneas de pedido (`library.order.line`), cuando el dependiente selecciona un libro en el desplegable, queremos que el precio de venta se autocomplete automáticamente con el precio oficial de catálogo, y que si el libro está agotado aparezca un aviso en pantalla:

```python title="code/gestilibro/models/library_order.py"
@api.onchange('book_id')
def _onchange_book_id(self):
    if self.book_id:
        # Autocompletar precio de venta
        self.price_unit = self.book_id.list_price
        
        # Advertir al usuario si no hay disponibilidad
        if self.book_id.state == 'sold_out':
            return {
                'warning': {
                    'title': 'Aviso de Catálogo',
                    'message': f'El libro "{self.book_id.name}" figura como AGOTADO en el catálogo general.',
                }
            }
```

---

### 🛠️ Ejercicio Guiado 3.3: Comprobación de Onchange y Totales

!!! example "Reto interactivo para el alumno"
    1. Ve a **GestiLibro → Ventas → Pedidos de Venta** y pulsa en **Nuevo**.
    2. En la sección superior (*Datos del Cliente y Venta*), selecciona un **Cliente** y en el campo **Tienda Física** (justo debajo del cliente) elige una de las tiendas dadas de alta (ej. *"Sucursal Centro"*).
    3. En la tabla inferior de líneas del pedido (*Líneas del Pedido*), pulsa *"Agregar una línea"* y elige un libro.
    4. **Comprobación:** Observa cómo el campo *Precio Unitario* se completa solo con el precio del libro.
    5. Modifica la cantidad a `3` y observa cómo el subtotal de la línea y el total del pedido se actualizan en tiempo real.

![Campos calculados y evento onchange en pedidos](assets/images/ud05_10_campos_calculados_onchange.png "Formulario de pedido calculando totales en tiempo real con onchange de precio")

!!! tip "Captura requerida: `assets/images/ud05_10_campos_calculados_onchange.png`"
    **Qué debe mostrar la imagen:** Formulario de un pedido de venta con dos líneas añadidas, mostrando los precios autocompletados y el sumatorio total al pie.

---

### Paso 5: Botones de Acción y Gestión del Ciclo de Vida

Los botones en las cabeceras de los formularios ejecutan métodos de Python mediante el atributo `type="object"`.

#### 1. Cabecera con Barra de Estado (`<header>`)
En la vista formulario de `library.order`, colocamos los botones de acción junto al widget `statusbar`:

```xml title="code/gestilibro/views/library_order_views.xml"
<header>
    <button name="action_confirm" 
            string="Confirmar Pedido" 
            type="object" 
            class="btn-primary" 
            invisible="state != 'draft'"/>
    <button name="action_draft" 
            string="Volver a Borrador" 
            type="object" 
            invisible="state != 'canceled'"/>
    <button name="action_cancel" 
            string="Cancelar Pedido" 
            type="object" 
            class="btn-secondary" 
            invisible="state in ('invoiced', 'canceled')"/>
    <field name="state" widget="statusbar" statusbar_visible="draft,confirmed,invoiced"/>
</header>
```

#### 2. Lógica de Descuento de Stock al Confirmar
Cuando se pulsa el botón *"Confirmar Pedido"*, Odoo ejecuta el método `action_confirm()` en Python. Aquí validamos que haya stock suficiente en la tienda elegida y restamos las unidades vendidas:

```python title="code/gestilibro/models/library_order.py"
def action_confirm(self):
    for order in self:
        if not order.order_line_ids:
            raise UserError('No se puede confirmar un pedido vacío.')

        for line in order.order_line_ids:
            # Buscar el registro de stock de ese libro en esa tienda
            stock_record = self.env['library.store.stock'].search([
                ('store_id', '=', order.store_id.id),
                ('book_id', '=', line.book_id.id),
            ], limit=1)

            if not stock_record or stock_record.quantity < line.quantity:
                available = stock_record.quantity if stock_record else 0
                raise ValidationError(
                    f'Stock insuficiente en la tienda "{order.store_id.name}" para el libro "{line.book_id.name}". '
                    f'Disponible: {available}, Solicitado: {line.quantity}.'
                )

            # Descontar físicamente el stock
            stock_record.quantity -= line.quantity

        order.state = 'confirmed'
```

---

### 🛠️ Ejercicio Guiado 3.4: Ciclo de Venta y Control de Existencias

!!! example "Reto interactivo para el alumno"
    1. Comprueba el stock de tu libro en la *"Sucursal Centro"* (por ejemplo, `5` unidades).
    2. Crea un pedido de venta en esa misma sucursal solicitando `2` unidades y pulsa en **Confirmar Pedido**.
    3. Vuelve a la ficha del libro: ¿cuántas unidades quedan ahora en esa tienda? (Deberían quedar `3`).
    4. Intenta crear otro pedido en la misma tienda pidiendo `10` unidades y confirma. ¿Qué mensaje muestra Odoo?

![Botones de acción y barra de estados](assets/images/ud05_11_botones_accion_estados.png "Pedido confirmado en Odoo con barra statusbar y stock descontado")

!!! tip "Captura requerida: `assets/images/ud05_11_botones_accion_estados.png`"
    **Qué debe mostrar la imagen:** Pedido en estado "Confirmado" mostrando los botones correspondientes y la barra de estado avanzada.

---

### Paso 6: Integridad de Datos: Restricciones SQL frente a Python

Para evitar datos corruptos o ilógicos en el sistema disponemos de dos niveles de protección:

#### 1. Restricciones SQL (`_sql_constraints`)
Se definen como una lista de tuplas en el modelo con la estructura `(nombre_unico, clausula_sql, mensaje_error)`:

```python title="code/gestilibro/models/library_book.py"
_sql_constraints = [
    ('unique_isbn', 'unique(isbn)', 'Ya existe otro libro registrado con este número ISBN.'),
    ('check_positive_list_price', 'CHECK(list_price >= 0)', 'El precio de venta debe ser mayor o igual a 0.'),
    ('check_positive_cost_price', 'CHECK(cost_price >= 0)', 'El precio de coste debe ser mayor o igual a 0.'),
]
```

Ventajas:

- Máxima eficiencia: las ejecuta directamente PostgreSQL en milisegundos.
- Atomicidad: impiden duplicados incluso ante accesos concurrentes de múltiples usuarios a la vez.

#### 2. Restricciones en Python (`@api.constrains`)
Se utilizan cuando la regla requiere lógica compleja, expresiones regulares o comprobación de varios campos relacionados:

```python title="code/gestilibro/models/library_book.py"
@api.constrains('isbn')
def _check_isbn(self):
    for book in self:
        if book.isbn:
            clean_isbn = re.sub(r'[-\s]', '', book.isbn)
            if len(clean_isbn) not in (10, 13) or not clean_isbn.isdigit():
                raise ValidationError(
                    f'El ISBN "{book.isbn}" no es válido. Debe contener exactamente 10 o 13 dígitos numéricos.'
                )

@api.constrains('cost_price', 'list_price')
def _check_prices(self):
    for book in self:
        if book.cost_price > book.list_price and book.list_price > 0:
            raise ValidationError(
                f'El precio de coste ({book.cost_price:.2f} €) no puede superar al precio de venta ({book.list_price:.2f} €).'
            )
```

![Error de validación emergente al violar una restricción](assets/images/ud05_12_error_restriccion_validation.png "Ventana modal de ValidationError en Odoo 18 ante datos incorrectos")

!!! tip "Captura requerida: `assets/images/ud05_12_error_restriccion_validation.png`"
    **Qué debe mostrar la imagen:** Ventana emergente de error de Odoo mostrando el mensaje de validación tras intentar guardar un precio de coste mayor que el de venta.

---

## 4. Ciclo de Despliegue y Verificación Técnica

Al incorporar nuevos modelos en Python y nuevas tablas en PostgreSQL, **es obligatorio reiniciar el servicio Odoo**:

```bash
docker restart gestilibro_odoo18
docker exec -it gestilibro_odoo18 odoo -d moduls_developer --db_host=db --db_user=odoo --db_password=odoo -u library --stop-after-init
```

Comprobación de tablas nuevas en PostgreSQL:
```bash
docker exec -it gestilibro_db psql -U odoo -d moduls_developer -c "\dt library_*"
```

Deberás ver listadas todas las tablas del sistema:

- `library_book`
- `library_author`
- `library_publisher`
- `library_store`
- `library_store_stock`
- `library_order`
- `library_order_line`
- `library_book_author_rel` (tabla Many2many)

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`ValueError: Compute method failed to assign library.book.total_stock`** | El método `@api.depends` no asignó un valor a algún registro del bucle `self`. | Asegúrate de que todas las ramas condicionales del bucle asignen un valor numérico (ej. `0`). |
| **`RecursionError: maximum recursion depth exceeded`** | Un campo calculado se incluye a sí mismo dentro de su propio decorador `@api.depends`. | Revisa la lista de campos en `@api.depends`; nunca debe contener el propio campo que se está calculando. |
| **El onchange no actualiza los datos en pantalla** | Se está usando `order_line_ids` sin instanciar o se intenta hacer operaciones de base de datos directas (`self.env.cr.execute`) en lugar de modificar los campos de `self`. | En un método `@api.onchange`, modifica directamente los atributos del objeto en memoria (`self.price_unit = ...`). |
| **`psycopg2.errors.UniqueViolation`** | Se ha violado una restricción `_sql_constraints` (ej. ISBN duplicado o tienda-libro repetido). | Odoo captura la excepción y muestra el mensaje amigable configurado en la tupla. |

---

## 6. Mini-Retos de Ampliación de Fin de Bloque

Consolida la lógica aprendida con estos desafíos avanzados:

1. **Descuento de Cortesía en Pedidos:** Añade a `library.order.line` un campo `discount` de tipo `Float` (porcentaje de descuento entre 0 y 100). Modifica el cálculo de `price_subtotal` para que aplique el descuento:  
   `subtotal = cantidad * precio_unidad * (1.0 - (descuento / 100.0))`.

2. **Restricción de Descuento Máximo:** Añade una validación con `@api.constrains('discount')` en `library.order.line` para que ningún vendedor pueda aplicar un descuento superior al 30% en un libro.
3. **Restauración de Stock al Cancelar:** En `library.order`, comprueba que si un pedido en estado *"Confirmado"* pasa a *"Cancelado"* mediante el botón `action_cancel()`, el stock devuelto se reincorpore a la tienda correspondiente.

??? success "Solución a los Mini-Retos del Bloque 3"
    1. En `models/library_order.py` (`LibraryOrderLine`):
       ```python
       discount = fields.Float(string='% Descuento', default=0.0)

       @api.depends('quantity', 'price_unit', 'discount')
       def _compute_price_subtotal(self):
           for line in self:
               base_price = line.quantity * line.price_unit
               line.price_subtotal = base_price * (1.0 - (line.discount / 100.0))

       @api.constrains('discount')
       def _check_discount(self):
           for line in self:
               if line.discount < 0 or line.discount > 30.0:
                   raise ValidationError('El descuento permitido debe estar comprendido entre el 0% y el 30%.')
       ```
    
    2. En `views/library_order_views.xml`, añade la columna dentro de `<list editable="bottom">`:
       ```xml
       <field name="discount"/>
       ```

---

## 7. Referencias Oficiales

- [Odoo 18 Developer Documentation - Chapter 7: Relations Between Models](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/07_relations.html)
- [Odoo 18 Developer Documentation - Chapter 8: Computed Fields And Onchanges](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/08_compute_onchange.html)
- [Odoo 18 Developer Documentation - Chapter 9: Ready For Some Action?](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/09_actions.html)
- [Odoo 18 Developer Documentation - Chapter 10: Constraints](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/10_constraints.html)
- [Odoo ORM API: Decorators and Constraints Reference](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/orm.html#decorators)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 3

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_08_relaciones_many2one_many2many.png` | Formulario de libro con campos Editorial (`Many2one`) y Autores (`Many2many` tags). |
| `assets/images/ud05_09_vista_inline_stock_tiendas.png` | Tabla editable inline en la pestaña "Stock por Tienda" mostrando existencias por sucursal. |
| `assets/images/ud05_10_campos_calculados_onchange.png` | Formulario de pedido de venta calculando subtotales y autocompletando precio con onchange. |
| `assets/images/ud05_11_botones_accion_estados.png` | Pedido confirmado con botones visibles y barra statusbar en estado activo. |
| `assets/images/ud05_12_error_restriccion_validation.png` | Modal de error de Odoo mostrando la excepción `ValidationError` ante datos inválidos. |
