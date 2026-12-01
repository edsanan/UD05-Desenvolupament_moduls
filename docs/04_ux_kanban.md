# Bloque 4: Experiencia de Usuario, Vistas Avanzadas y Kanban (Odoo 18)

---

## 1. Escenario y Objetivo de Negocio

En los bloques anteriores construimos la base relacional y la lógica de negocio de **GestiLibro**. Sin embargo, un ERP no solo debe ser funcionalmente robusto; también debe ofrecer una **experiencia de usuario (UX)** ágil, intuitiva y visualmente atractiva para el personal de la librería:

- **Los dependientes y libreros** necesitan identificar libros de un vistazo mediante portadas, estados visuales y niveles de prioridad destacados, sin verse obligados a abrir cada registro uno a uno.
- **Los responsables de tienda** requieren paneles tipo **Kanban** donde mover libros entre estados mediante arrastrar y soltar (*drag & drop*), monitoreando la distribución del catálogo con barras de progreso.
- **La navegación debe ser contextual:** desde la ficha de un libro debe ser posible consultar inmediatamente cuántos pedidos de venta acumula a través de un botón estadístico (**Stat Button**), y desde la ficha de un autor se debe poder acceder directamente a todo su catálogo publicado.
- **Los datos económicos** deben presentarse en su divisa correspondiente (€) con formato monetario profesional, y los listados deben admitir ordenación manual personalizada.

```mermaid
flowchart LR
    A["Vista Lista & Kanban"] -->|"Smart Navigation"| B["Ficha Libro (Form)"]
    B -->|"Stat Button: Ventas"| C["Pedidos del Libro"]
    B -->|"M2M: Autores"| D["Ficha Autor"]
    D -->|"Stat Button: Libros"| A
```

---

## 2. Mapa de Ficheros del Bloque 4

Actualizaremos modelos y vistas para enriquecer la experiencia de usuario:

```text
code/gestilibro/
├── models/
│   ├── library_book.py        # Campos sequence, priority, is_favorite, color, currency_id, group_expand y smart button
│   ├── library_author.py      # Método de navegación y smart button hacia el catálogo de libros
│   └── library_store.py       # Relación de pedidos y smart button en la ficha de la tienda
└── views/
    ├── library_book_views.xml   # Vista Kanban nativa Odoo 18 (<t t-name="card"> y <t t-name="menu">), stat button y widgets
    ├── library_author_views.xml # Stat button contextual en la ficha del autor
    └── library_store_views.xml  # Stat button contextual en la ficha de la tienda
```

---

## 3. Desarrollo Guiado Paso a Paso

---

### Paso 1: Ordenación por Defecto y Reordenación Manual (`_order` y widget `handle`)

En Odoo, cuando abres una vista de lista o Kanban, el ORM ordena los registros mediante el atributo de clase `_order`. Si no se especifica, Odoo ordena por `id` ascendente.

En un catálogo editorial, resulta fundamental ordenar primero por preferencia manual, después por prioridad destacada y finalmente por orden alfabético:

```python title="code/gestilibro/models/library_book.py"
class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Libro de la Librería'
    _order = 'sequence, priority desc, name, id desc'
```

#### Anatomía del Campo `sequence`

Para permitir que el usuario reordene las filas **arrastrando y soltar** con el ratón en la vista de lista, se añade un campo entero denominado por convención `sequence`:

```python title="code/gestilibro/models/library_book.py"
sequence = fields.Integer(
    string='Secuencia',
    default=10,
    help='Permite ordenar manualmente los libros mediante arrastrar y soltar',
)
```

En la vista `<list>`, la primera columna se declara con el widget especial `handle`:

```xml title="code/gestilibro/views/library_book_views.xml"
<list string="Libros">
    <field name="sequence" widget="handle"/>
    <field name="name" string="Título"/>
    <!-- ... resto de columnas ... -->
</list>
```

![Reordenación manual con controlador handle en vista lista](assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png "Arrastrar y soltar filas en Odoo 18 mediante widget handle")

!!! tip "Captura requerida: `assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png`"
    **Qué debe mostrar la imagen:** Vista de lista de libros en Odoo mostrando el icono de arrastre a la izquierda de cada fila y el cursor reposicionando una obra.

---

### ✍️ Tu turno: Ejercicio Guiado 4.1 (Reordenación en Vivo)

!!! example "Reto interactivo para el alumno"
    1. Revisa en `code/gestilibro/models/library_book.py` la definición de `_order` y del campo entero `sequence`.
    2. Comprueba en `code/gestilibro/views/library_book_views.xml` que `<field name="sequence" widget="handle"/>` ocupa la primera posición dentro de `<list>`.
    3. Reinicia el contenedor, actualiza el módulo y accede a **GestiLibro → Catálogo → Libros** (cambiando al icono de vista **Lista** en la esquina superior derecha).
    4. 👉 **Comprobación práctica:** Haz clic sobre el icono de arrastre a la izquierda de cualquier libro y muévelo a la primera posición. Recarga la página con `F5`: ¿conserva la nueva posición en la base de datos?

---

### Paso 2: Widgets Modernos de Odoo 18 para Catálogo y Ventas

Los **widgets** transforman la representación visual de los datos en la interfaz web sin necesidad de escribir JavaScript. Odoo 18 ofrece una colección de widgets declarativos de alto impacto:

| Widget | Tipo de Campo Compatible | Comportamiento en Pantalla |
| :--- | :--- | :--- |
| `widget="priority"` | `fields.Selection` con claves `'0'`, `'1'`, `'2'`, `'3'` | Muestra estrellas clicables (★★★) para marcar el nivel de relevancia comercial. |
| `widget="boolean_favorite"` | `fields.Boolean` | Muestra una estrella única para marcar elementos favoritos o destacados. |
| `widget="boolean_toggle"` | `fields.Boolean` | Transforma la casilla de verificación tradicional en un interruptor deslizante. |
| `widget="monetary"` | `fields.Float` o `fields.Monetary` | Formatea el importe con decimales y el símbolo de la moneda (`€`). Requiere un campo `currency_id`. |
| `widget="badge"` | `fields.Selection` o `fields.Many2one` | Envuelve el texto en una píldora coloreada según atributos `decoration-*`. |
| `widget="image"` | `fields.Binary` | Renderiza la imagen con soporte de edición y previsualización. |

#### Definición de Prioridad, Favoritos y Moneda en Python

Añadimos en `library.book` los campos que alimentarán estos widgets:

```python title="code/gestilibro/models/library_book.py"
priority = fields.Selection(
    selection=[
        ('0', 'Normal'),
        ('1', 'Baja'),
        ('2', 'Alta'),
        ('3', 'Destacado'),
    ],
    string='Prioridad',
    default='0',
)
is_favorite = fields.Boolean(
    string='Favorito',
    default=False,
)
currency_id = fields.Many2one(
    comodel_name='res.currency',
    string='Moneda',
    default=lambda self: self.env.company.currency_id,
    help='Moneda utilizada para los precios y márgenes comerciales',
)
```

#### Diferencia clave en Odoo 18: `invisible="1"` vs `column_invisible="1"`

Para que `widget="monetary"` pueda leer el símbolo de la moneda, el campo `currency_id` debe estar cargado en la vista, pero oculto al usuario:

- **En vistas `<form>`:** se oculta con `invisible="1"`:

```xml title="code/gestilibro/views/library_book_views.xml (vista form)"
<field name="currency_id" invisible="1"/>
<field name="cost_price" widget="monetary" options="{'currency_field': 'currency_id'}"/>
<field name="list_price" widget="monetary" options="{'currency_field': 'currency_id'}"/>
<field name="profit_margin" widget="monetary" options="{'currency_field': 'currency_id'}" readonly="1"/>
```

- **En vistas `<list>`:** en Odoo 18 se utiliza **`column_invisible="1"`** (ya que `invisible="1"` solo ocultaría el contenido de la celda pero dejaría visible el encabezado de la columna):

```xml title="code/gestilibro/views/library_book_views.xml (vista list)"
<field name="list_price" widget="monetary" options="{'currency_field': 'currency_id'}" sum="Total PVP"/>
<field name="currency_id" column_invisible="1"/>
```

![Widgets modernos de prioridad, divisas y conmutadores en Odoo 18](assets/images/ud05_15_widgets_modernos_priority_badge.png "Campos interactivos con priority, monetary y badges")

!!! tip "Captura requerida: `assets/images/ud05_15_widgets_modernos_priority_badge.png`"
    **Qué debe mostrar la imagen:** Formulario de un libro mostrando estrellas de prioridad interactivas en la cabecera, precios formateados con el símbolo del euro (€) y el margen en formato monetario.

---

### ✍️ Tu turno: Ejercicio Guiado 4.2 (Estrellas y Divisas en Vivo)

!!! example "Reto interactivo para el alumno"
    1. Abre la ficha de cualquier libro en **GestiLibro → Catálogo → Libros**.
    2. Comprueba que los campos **Precio de Coste**, **Precio de Venta** y **Margen Comercial** muestran automáticamente el símbolo de moneda (`€`).
    3. Haz clic sobre la tercera estrella de **Prioridad** y marca también la estrella de **Favorito** en la cabecera del título.
    4. 👉 **Comprobación práctica:** Cambia a la vista **Lista** (`<list>`). Intenta pulsar directamente sobre las estrellas de prioridad de otro libro sin abrir su formulario: ¿permite Odoo actualizar el valor al vuelo desde la propia tabla?

---

### Paso 3: Botones Estadísticos Inteligentes (*Stat Buttons*)

Los **Stat Buttons** (o *Smart Buttons*) son botones situados en la esquina superior derecha del formulario, dentro de un contenedor `<div class="oe_button_box" name="button_box">`.

Tienen dos funciones esenciales:

- **Mostrar una métrica resumen:** número de pedidos de venta asociados al libro, número de obras de un autor, pedidos despachados en una tienda, etc.
- **Actuar como enlace contextual:** al hacer clic, ejecutan un método Python que devuelve un diccionario `ir.actions.act_window` con un dominio (`domain`) filtrado exclusivamente para los registros vinculados a la ficha actual.

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario (Librero)
    participant V as Ficha Libro (Form)
    participant ORM as ORM Odoo
    participant L as Vista Pedidos (List)

    U->>V: Clic en Stat Button "Ventas (2)"
    V->>ORM: Invoca action_view_orders()
    ORM->>ORM: Recupera los IDs de pedidos vinculados a las líneas del libro
    ORM-->>L: Devuelve acción act_window con domain=[('id', 'in', order_ids)]
    L-->>U: Presenta los pedidos de venta correspondientes
```

#### 1. Implementación en Python (`library_book.py`)

Primero definimos la relación inversa `One2many` hacia las líneas de pedido, calculamos cuántos pedidos únicos incluyen el libro y programamos la acción de navegación:

```python title="code/gestilibro/models/library_book.py"
order_line_ids = fields.One2many(
    comodel_name='library.order.line',
    inverse_name='book_id',
    string='Líneas de Venta',
)
order_count = fields.Integer(
    string='Nº de Ventas',
    compute='_compute_order_count',
    help='Número de pedidos en los que se ha vendido este libro',
)

@api.depends('order_line_ids.order_id')
def _compute_order_count(self):
    for book in self:
        book.order_count = len(book.order_line_ids.mapped('order_id'))

def action_view_orders(self):
    """Abre la vista de pedidos de venta en los que participa este libro."""
    self.ensure_one()
    order_ids = self.order_line_ids.mapped('order_id').ids
    return {
        'name': f'Ventas de {self.name}',
        'type': 'ir.actions.act_window',
        'res_model': 'library.order',
        'view_mode': 'list,form',
        'domain': [('id', 'in', order_ids)],
        'context': {'create': False},
    }
```

!!! info "Uso de `self.ensure_one()` y `.mapped()`"
    - `self.ensure_one()` garantiza que el método solo se ejecute sobre un único registro (si llegara un conjunto vacío o múltiple, lanzaría una excepción controlada).
    - `self.order_line_ids.mapped('order_id')` extrae los pedidos sin duplicados (aunque un mismo libro apareciera en dos líneas del mismo pedido, solo cuenta como una venta).

#### 2. Declaración en la Vista XML (`library_book_views.xml`)

Dentro de la etiqueta `<sheet>`, situamos el bloque `oe_button_box` antes de la portada y del título:

```xml title="code/gestilibro/views/library_book_views.xml"
<sheet>
    <div class="oe_button_box" name="button_box">
        <button class="oe_stat_button" 
                type="object" 
                name="action_view_orders" 
                icon="fa-shopping-cart">
            <field name="order_count" widget="statinfo" string="Ventas"/>
        </button>
    </div>
    <!-- ... portada, título y resto de campos ... -->
</sheet>
```

#### 3. Smart Button en Autores (`library_author_views.xml`)

De igual forma, en la ficha del autor incorporamos un botón estadístico que invoca `action_view_books()` para navegar directamente hacia todas sus obras registradas:

```xml title="code/gestilibro/views/library_author_views.xml"
<div class="oe_button_box" name="button_box">
    <button class="oe_stat_button" 
            type="object" 
            name="action_view_books" 
            icon="fa-book">
        <field name="book_count" widget="statinfo" string="Libros"/>
    </button>
</div>
```

![Smart buttons con contadores estadísticos en cabecera de formulario](assets/images/ud05_14_smart_buttons_estadisticas.png "Stat buttons de Ventas en libros y Obras en autores")

!!! tip "Captura requerida: `assets/images/ud05_14_smart_buttons_estadisticas.png`"
    **Qué debe mostrar la imagen:** Ficha de un libro o autor mostrando el Stat Button en la esquina superior derecha con el contador numérico real.

---

### ✍️ Tu turno: Ejercicio Guiado 4.3 (Navegación Cruzada con Smart Buttons)

!!! example "Reto interactivo para el alumno"
    1. Accede a **GestiLibro → Ventas → Pedidos de Venta** y crea un pedido seleccionando un cliente y una tienda física.
    2. Agrega una línea con alguno de tus libros (ej. *"Don Quijote de la Mancha"*), indica cantidad `2` y guarda el pedido.
    3. Ahora ve a **GestiLibro → Catálogo → Libros** y abre la ficha de ese mismo libro.
    4. 👉 **Comprobación práctica:** Observa el Stat Button superior derecho (**Ventas**). ¿Muestra el contador actualizado? Haz clic sobre el botón: ¿te redirige automáticamente a la lista filtrada únicamente con los pedidos donde aparece ese libro? Prueba también el botón **Libros** dentro de **GestiLibro → Catálogo → Autores**.

---

### Paso 4: Vistas Kanban en Odoo 18 con Plantillas QWeb

La vista **Kanban** organiza los registros en tarjetas visuales distribuidas en columnas según un campo de agrupación (en nuestro caso, el `state` del libro: *Disponible*, *Agotado*, *Descatalogado*).

#### 1. Expandir Columnas Vacías (`group_expand=True`) y Color de Tarjeta

Antes de diseñar la vista XML, debemos preparar dos detalles esenciales en el modelo `library.book`:

1. **Campo `color`:** un campo `fields.Integer` que almacena el índice numérico de color de la paleta de Odoo (de 0 a 11).
2. **`group_expand=True` en `state`:** en Odoo 18, añadir `group_expand=True` a un campo `Selection` obliga a la vista Kanban a mostrar **todas las columnas de estado aunque todavía no haya libros en alguna de ellas**. Esto permite arrastrar tarjetas hacia columnas vacías desde el primer momento:

```python title="code/gestilibro/models/library_book.py"
color = fields.Integer(
    string='Índice de Color',
    help='Índice numérico de color para la vista Kanban',
)

state = fields.Selection(
    selection=[
        ('available', 'Disponible'),
        ('sold_out', 'Agotado'),
        ('discontinued', 'Descatalogado'),
    ],
    string='Estado del Libro',
    default='available',
    required=True,
    group_expand=True,
)
```

#### 2. Arquitectura Oficial de Kanban en Odoo 18

Odoo 18 introdujo una remodelación profunda de las vistas Kanban respecto a versiones anteriores (16/17). Sus elementos nativos son:

- **`highlight_color="color"`** en la etiqueta `<kanban>`: dibuja automáticamente el borde izquierdo coloreado en la tarjeta según el color elegido.
- **`<progressbar>`**: barra visual en la cabecera de cada columna para ver proporciones de estado.
- **`<t t-name="menu">`**: sustituye al antiguo `<div class="o_dropdown_kanban">`. Odoo genera automáticamente el botón desplegable de tres puntos en la esquina de la tarjeta.
- **`<field name="color" widget="kanban_color_picker"/>`**: selector de color nativo de Odoo 18 dentro del menú (reemplaza al obsoleto `<ul class="oe_kanban_colorpicker"/>`).
- **`<t t-name="card">`**: plantilla principal de la tarjeta (reemplaza al obsoleto `kanban-box`), estructurada semánticamente con `<aside>` (portada) y `<main>` (datos).

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="view_library_book_kanban" model="ir.ui.view">
    <field name="name">library.book.kanban</field>
    <field name="model">library.book</field>
    <field name="arch" type="xml">
        <kanban highlight_color="color" sample="1" default_group_by="state">
            <!-- Campos cargados en memoria para expresiones QWeb -->
            <field name="id"/>
            <field name="name"/>
            <field name="author_ids"/>
            <field name="publisher_id"/>
            <field name="list_price"/>
            <field name="currency_id"/>
            <field name="state"/>
            <field name="priority"/>
            <field name="is_favorite"/>
            <field name="cover_image"/>
            <field name="color"/>
            <field name="total_stock"/>

            <!-- Barra de progreso superior por estado -->
            <progressbar field="state" colors='{"available": "success", "sold_out": "warning", "discontinued": "danger"}'/>

            <templates>
                <!-- Menú contextual nativo de Odoo 18 (botón de tres puntos) -->
                <t t-name="menu">
                    <t t-if="widget.editable">
                        <a role="menuitem" type="open" class="dropdown-item">Editar</a>
                    </t>
                    <t t-if="widget.deletable">
                        <a role="menuitem" type="delete" class="dropdown-item">Eliminar</a>
                    </t>
                    <field name="color" widget="kanban_color_picker"/>
                </t>

                <!-- Cuerpo principal de la tarjeta -->
                <t t-name="card" class="row g-0">
                    <!-- Columna izquierda: Portada del libro -->
                    <aside class="col-3 text-center pe-2">
                        <field name="cover_image" widget="image" options="{'img_class': 'o_image_64_contain mw-100'}" alt="Portada"/>
                    </aside>

                    <!-- Columna derecha: Información principal -->
                    <main class="col-9 ps-1">
                        <div class="d-flex align-items-center mb-1">
                            <field name="is_favorite" widget="boolean_favorite" nolabel="1" class="me-1"/>
                            <field name="priority" widget="priority" nolabel="1"/>
                        </div>

                        <div class="fw-bold fs-6 text-truncate mb-1">
                            <field name="name"/>
                        </div>

                        <div class="text-muted small text-truncate mb-1">
                            <field name="author_ids" widget="many2many_tags"/>
                        </div>

                        <div class="d-flex align-items-center justify-content-between mt-2">
                            <span class="fw-bold text-primary">
                                <field name="list_price" widget="monetary" options="{'currency_field': 'currency_id'}"/>
                            </span>
                            <div>
                                <span t-if="record.total_stock.raw_value == 0" class="badge bg-danger me-1">¡Sin Stock!</span>
                                <field name="state" 
                                       widget="badge" 
                                       decoration-success="state == 'available'" 
                                       decoration-warning="state == 'sold_out'" 
                                       decoration-danger="state == 'discontinued'"/>
                            </div>
                        </div>
                    </main>
                </t>
            </templates>
        </kanban>
    </field>
</record>
```

#### 3. Activación en la Acción de Ventana

Para que Odoo muestre la vista Kanban por defecto al entrar en **Catálogo → Libros**, actualizamos `view_mode` en `action_library_book`. Además, retiramos el filtro predeterminado `search_default_filter_available` del Bloque 2 para que el tablero muestre simultáneamente los libros de las tres columnas (*Disponible*, *Agotado* y *Descatalogado*):

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="action_library_book" model="ir.actions.act_window">
    <field name="name">Catálogo de Libros</field>
    <field name="res_model">library.book</field>
    <field name="view_mode">kanban,list,form</field>
    <field name="context">{}</field>
</record>
```

![Vista Kanban de libros en Odoo 18 agrupada por columnas de estado](assets/images/ud05_13_vista_kanban_libros.png "Tarjetas Kanban con portadas, autores, precios y barra de progreso")

!!! tip "Captura requerida: `assets/images/ud05_13_vista_kanban_libros.png`"
    **Qué debe mostrar la imagen:** Pantalla principal de Libros en modo Kanban, organizada en tres columnas según el estado (*Disponible*, *Agotado*, *Descatalogado*), con tarjetas que muestren portadas, insignias de estado y al menos una tarjeta marcada con color lateral.

---

### ✍️ Tu turno: Ejercicio Guiado 4.4 (Drag & Drop y Selector de Color en Kanban)

!!! example "Reto interactivo para el alumno"
    1. Accede al menú **GestiLibro → Catálogo → Libros**: ahora se abrirá directamente en modo **Kanban** con las tres columnas (*Disponible*, *Agotado*, *Descatalogado*).
    2. Abre uno de tus libros, súbele una imagen cualquiera como **Portada** y guarda los cambios. Vuelve a la vista Kanban para ver la portada en miniatura.
    3. Pasa el ratón sobre la esquina superior derecha de una tarjeta, pulsa en el menú de tres puntos (`⋮`) y selecciona un **color** de la paleta: observa cómo aparece la franja lateral de color.
    4. 👉 **Comprobación práctica:** Arrastra una tarjeta desde la columna **Disponible** hasta la columna **Agotado**. A continuación, haz clic para abrir la ficha del libro: ¿se ha actualizado automáticamente su estado en la barra `statusbar` superior?

---

## 4. Ciclo de Despliegue y Verificación Técnica

Al haber añadido nuevos campos en Python (`sequence`, `priority`, `is_favorite`, `color`, `currency_id`, `group_expand=True`) y modificado las vistas XML, es imprescindible reiniciar el contenedor y actualizar el módulo:

```bash
docker restart gestilibro_odoo18
docker exec -it gestilibro_odoo18 odoo -d moduls_developer --db_host=db --db_user=odoo --db_password=odoo -u library --stop-after-init
```

Comprobación en el navegador:

1. Accede a `http://localhost:8069` en modo desarrollador (`?debug=1`) y realiza un refresco forzado (`Ctrl+Shift+R`).
2. Entra en **GestiLibro → Catálogo → Libros**.
3. En la esquina superior derecha comprueba los selectores de vista (**Kanban** y **Lista**).
4. Verifica el agrupamiento en tres columnas, el selector de colores en las tarjetas, el arrastre en la vista lista y los Stat Buttons en libros, autores y tiendas.

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`Field 'color' does not exist in model 'library.book'`** | Se ha añadido `highlight_color="color"` o `kanban_color_picker` al Kanban pero falta declarar `color = fields.Integer()` en Python (o no se reinició Docker). | Añade el campo `color` en Python, ejecuta `docker restart gestilibro_odoo18` y actualiza con `-u library`. |
| **El selector de color no pinta el borde de la tarjeta** | Falta el atributo `highlight_color="color"` en la etiqueta `<kanban>` o se ha usado el antiguo `<ul class="oe_kanban_colorpicker"/>`. | En Odoo 18 usa `highlight_color="color"` en `<kanban>` y `<field name="color" widget="kanban_color_picker"/>` dentro de `<t t-name="menu">`. |
| **Solo aparece la columna "Disponible" y no puedo arrastrar a "Agotado"** | El campo `state` no tiene `group_expand=True`, o sigue activo el filtro `Disponibles` en la barra de búsqueda. | Añade `group_expand=True` al campo `state` y retira `search_default_filter_available` del contexto de la acción. |
| **En la vista `<list>` aparece una columna vacía llamada "Moneda"** | Se utilizó `invisible="1"` en lugar de `column_invisible="1"` sobre `currency_id` dentro de `<list>`. | En Odoo 18, usa siempre `column_invisible="1"` para ocultar columnas técnicas en vistas de lista. |
| **`ValueError: Unknown template 'kanban-box'`** | Se ha copiado una plantilla obsoleta de tutoriales de Odoo 16 o anteriores. | En Odoo 18 la plantilla principal de tarjeta se llama obligatoriamente `<t t-name="card">`. |
| **El Stat Button no navega al hacer clic** | El método Python no devuelve un diccionario de acción válido (`'type': 'ir.actions.act_window'`). | Verifica que el método use `self.ensure_one()` y retorne un diccionario con `res_model`, `view_mode` y `domain`. |

---

## 6. Mini-Retos de Ampliación de Fin de Bloque

Aplica los conocimientos de UX y vistas avanzadas resolviendo los siguientes desafíos:

1. **Filtros Rápidos de Obras Destacadas y Favoritas:** En la vista de búsqueda de libros (`view_library_book_search`), añade dos nuevos filtros para localizar libros con prioridad alta o destacada (`priority in ('2', '3')`) y libros marcados como favoritos (`is_favorite == True`).
2. **Stat Button de Pedidos en Tiendas:** En el modelo de tiendas físicas (`library.store`), añade la relación `One2many` hacia los pedidos (`order_ids`), un campo calculado `order_count` y un botón estadístico en `library_store_views.xml` para abrir los pedidos despachados en esa sucursal.
3. **Insignia de Alerta de Stock en Kanban:** En la plantilla QWeb de la tarjeta Kanban (`<t t-name="card">`), asegúrate de declarar `<field name="total_stock"/>` en `<kanban>` y muestra una insignia roja `¡Sin Stock!` cuando `record.total_stock.raw_value == 0`.

??? success "Solución a los Mini-Retos del Bloque 4"
    1. En `views/library_book_views.xml`, dentro de `<search>`:
       ```xml
       <filter string="Destacados (Alta Prioridad)" 
               name="filter_priority_high" 
               domain="[('priority', 'in', ('2', '3'))]"/>
       <filter string="Favoritos" 
               name="filter_favorites" 
               domain="[('is_favorite', '=', True)]"/>
       ```

    2. En `models/library_store.py`:
       ```python
       order_ids = fields.One2many(
           comodel_name='library.order',
           inverse_name='store_id',
           string='Pedidos Realizados',
       )
       order_count = fields.Integer(
           string='Nº de Pedidos',
           compute='_compute_order_count',
       )

       @api.depends('order_ids')
       def _compute_order_count(self):
           for store in self:
               store.order_count = len(store.order_ids)

       def action_view_store_orders(self):
           self.ensure_one()
           return {
               'name': f'Pedidos en {self.name}',
               'type': 'ir.actions.act_window',
               'res_model': 'library.order',
               'view_mode': 'list,form',
               'domain': [('store_id', '=', self.id)],
               'context': {'default_store_id': self.id},
           }
       ```
       Y en `views/library_store_views.xml` (dentro de `<sheet>`):
       ```xml
       <div class="oe_button_box" name="button_box">
           <button class="oe_stat_button" 
                   type="object" 
                   name="action_view_store_orders" 
                   icon="fa-shopping-bag">
               <field name="order_count" widget="statinfo" string="Pedidos"/>
           </button>
       </div>
       ```

    3. En `views/library_book_views.xml`, declara `<field name="total_stock"/>` antes de `<templates>` y dentro de `<t t-name="card">`:
       ```xml
       <span t-if="record.total_stock.raw_value == 0" class="badge bg-danger me-1">
           ¡Sin Stock!
       </span>
       ```

---

## 7. Referencias Oficiales

- [Odoo 18 Developer Documentation - Chapter 11: Add The Sprinkles](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/11_sprinkles.html)
- [Odoo 18 Developer Documentation - Chapter 14: A Brief History Of QWeb](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/14_qwebintro.html)
- [Odoo 18 View Architectures Reference: Kanban](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/views.html#kanban)
- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.1/getting-started/introduction/)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 4

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_13_vista_kanban_libros.png` | Vista Kanban de libros agrupada en tres columnas por estado, mostrando portadas, barra de progreso superior y color lateral en tarjeta. |
| `assets/images/ud05_14_smart_buttons_estadisticas.png` | Ficha de libro o autor con Stat Button en la cabecera mostrando el contador numérico y la navegación contextual. |
| `assets/images/ud05_15_widgets_modernos_priority_badge.png` | Formulario mostrando estrellas interactivas de prioridad, precios con divisa (€) y estados con badges. |
| `assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png` | Vista de lista mostrando el controlador de arrastrar y soltar (`handle`) para modificar el orden de las filas. |
