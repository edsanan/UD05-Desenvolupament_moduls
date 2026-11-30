# Bloque 4: Experiencia de Usuario, Vistas Avanzadas y Kanban (Odoo 18)

---

## 1. Escenario y Objetivo de Negocio

En los bloques anteriores construimos la base relacional y la lógica de negocio de **GestiLibro**. Sin embargo, un ERP no solo debe ser funcionalmente robusto; también debe ofrecer una **experiencia de usuario (UX)** ágil, intuitiva y visualmente atractiva para el personal de la librería:

- **Los dependientes y libreros** necesitan identificar libros de un vistazo mediante portadas, estados visuales y niveles de prioridad destacados, sin verse obligados a abrir cada registro uno a uno.
- **Los responsables de tienda** requieren paneles tipo **Kanban** donde mover pedidos o libros entre estados mediante arrastrar y soltar (*drag & drop*), monitoreando cuellos de botella con barras de progreso.
- **La navegación debe ser contextual:** desde la ficha de un libro debe ser posible consultar inmediatamente cuántas ventas acumula a través de un botón estadístico (**Stat Button**), y desde la ficha de un autor se debe poder acceder directamente a todo su catálogo publicado.
- **Los datos económicos** deben presentarse en su divisa correspondiente (€) con formato monetario profesional, y los listados deben admitir ordenación manual personalizada.

```mermaid
flowchart LR
    A["Vista Lista & Kanban"] -->|"Smart Navigation"| B["Ficha Libro (Form)"]
    B -->|"Stat Button: Ventas"| C["Pedidos del Libro"]
    B -->|"M2O: Autor"| D["Ficha Autor"]
    D -->|"Stat Button: Libros"| A
```

---

## 2. Mapa de Ficheros del Bloque 4

Actualizaremos modelos y vistas para enriquecer la experiencia de usuario:

```text
code/gestilibro/
├── models/
│   ├── library_book.py        # Nuevos campos: sequence, priority, is_favorite, color, currency_id y smart button
│   └── library_author.py      # Método de navegación y smart button hacia el catálogo de libros
└── views/
    ├── library_book_views.xml   # Vista Kanban nativa Odoo 18 (<t t-name="card">), stat button y widgets modernos
    └── library_author_views.xml # Stat button contextual en la ficha del autor
```

---

## 3. Desarrollo Guiado Paso a Paso

---

### Paso 1: Ordenación por Defecto y Reordenación Manual (`_order` y widget `handle`)

En Odoo, cuando abres una vista de lista o kanban, el ORM ordena los registros mediante el atributo de clase `_order`. Si no se especifica, Odoo ordena por `id` ascendente.

En un catálogo editorial, resulta fundamental ordenar por orden de preferencia comercial, prioridad o título:

```python
_order = 'sequence, priority desc, name, id desc'
```

#### Anatomía del Campo `sequence`
Para permitir que el usuario reordene las filas **arrastrando y soltando** con el ratón en la vista de lista, se añade un campo entero denominado por convención `sequence`:

```python
sequence = fields.Integer(
    string='Secuencia',
    default=10,
    help='Permite ordenar manualmente los libros mediante arrastrar y soltar',
)
```

En la vista `<list>`, la primera columna se declara con el widget especial `handle`:

```xml
<list string="Libros">
    <field name="sequence" widget="handle"/>
    <field name="name" string="Título"/>
    <!-- ... resto de columnas ... -->
</list>
```

![Reordenación manual con controlador handle en vista lista](assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png "Arrastrar y soltar filas en Odoo 18 mediante widget handle")

!!! tip "Captura requerida: `assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png`"
    **Qué debe mostrar la imagen:** Vista de lista de libros en Odoo mostrando el icono de puntos para arrastrar a la izquierda y el cursor reposicionando una fila.

!!! example "Reto interactivo para el alumno: Reordenación en Vivo"
    1. Abre `code/gestilibro/models/library_book.py` y comprueba la presencia de `sequence` y `_order`.
    2. En `code/gestilibro/views/library_book_views.xml`, sitúa `<field name="sequence" widget="handle"/>` como la primera columna de `<list>`.
    3. Actualiza el módulo en Odoo y accede a **GestiLibro → Libros**.
    4. 👉 **Tu turno:** Haz clic sobre el icono de seis puntos a la izquierda de cualquier libro y arrástralo hacia arriba o abajo. Recarga la página con F5: ¿conserva la posición que le has asignado manualmente?

---

### Paso 2: Widgets Modernos de Odoo 18 para Catálogo y Ventas

Los **widgets** transforman la representación HTML de los datos en la interfaz web sin necesidad de escribir código JavaScript. Odoo 18 incluye una colección de widgets declarativos de alto impacto:

| Widget | Tipo de Campo Compatible | Comportamiento en Pantalla |
| :--- | :--- | :--- |
| `widget="priority"` | `fields.Selection` con claves `'0'`, `'1'`, `'2'`, `'3'` | Muestra estrellas clicables (★☆☆☆) para marcar el nivel de interés. |
| `widget="boolean_favorite"` | `fields.Boolean` | Muestra una estrella única para marcar elementos favoritos o destacados. |
| `widget="boolean_toggle"` | `fields.Boolean` | Transforma la casilla de verificación tradicional en un interruptor deslizante. |
| `widget="monetary"` | `fields.Float` o `fields.Monetary` | Formatea el número con decimales y añade el símbolo de la moneda (`€`). Requiere un campo `currency_id`. |
| `widget="badge"` | `fields.Selection` o `fields.Many2one` | Envuelve el texto en una píldora coloreada según atributos `decoration-*`. |
| `widget="image"` | `fields.Binary` | Renderiza la imagen con soporte de zoom y previsualización. |

#### Configuración de Divisas y Precios Monetarios

Para que `widget="monetary"` funcione en campos `Float`, el modelo debe conocer la moneda de la compañía. Se añade un campo relacional hacia `res.currency`:

```python
currency_id = fields.Many2one(
    comodel_name='res.currency',
    string='Moneda',
    default=lambda self: self.env.company.currency_id,
    help='Moneda utilizada para los precios y márgenes comerciales',
)
```

Y en la vista XML se vincula mediante las opciones del widget:

```xml
<field name="currency_id" invisible="1"/>
<field name="list_price" widget="monetary" options="{'currency_field': 'currency_id'}"/>
```

![Widgets modernos de prioridad, divisas y conmutadores en Odoo 18](assets/images/ud05_15_widgets_modernos_priority_badge.png "Campos interactivos con priority, monetary y badges")

!!! tip "Captura requerida: `assets/images/ud05_15_widgets_modernos_priority_badge.png`"
    **Qué debe mostrar la imagen:** Formulario de un libro mostrando estrellas de prioridad interactivas, precios formateados con el símbolo del euro (€) y estados con badges.

!!! example "Reto interactivo para el alumno: Estrellas de Prioridad"
    1. Abre la ficha de cualquier libro en Odoo.
    2. Haz clic directamente sobre la tercera estrella de prioridad en la cabecera.
    3. Guarda el registro y vuelve a la vista de lista.
    4. 👉 **Tu turno:** Observa cómo las estrellas se pueden alternar tanto desde el formulario como directamente desde la propia tabla de la vista de lista sin tener que entrar a editar el registro.

---

### Paso 3: Botones Estadísticos Inteligentes (*Stat Buttons*)

Los **Stat Buttons** (o *Smart Buttons*) son botones situados en la esquina superior derecha del formulario (dentro de un contenedor `<div class="oe_button_box" name="button_box">`).

Tienen dos funciones esenciales:

- **Mostrar una métrica resumen:** número de ventas acumuladas, número de libros, facturas asociadas, etc.
- **Actuar como enlace contextual:** al hacer clic, abren la lista de registros vinculados aplicando un filtro automático para mostrar únicamente los que pertenecen a la ficha actual.

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario (Librero)
    participant V as Ficha Libro (Form)
    participant ORM as ORM Odoo
    participant L as Vista Pedidos (List)

    U->>V: Clic en Stat Button "Ventas (3)"
    V->>ORM: Invoca action_view_orders()
    ORM->>ORM: Busca pedidos vinculados a las líneas del libro
    ORM-->>L: Devuelve acción act_window con domain=[('id', 'in', ids)]
    L-->>U: Presenta los 3 pedidos de venta correspondientes
```

#### 1. Implementación en Python (`library_book.py`)

Primero definimos la relación inversa hacia las líneas de pedido y el método que calcula el total:

```python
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

@api.depends('order_line_ids')
def _compute_order_count(self):
    for book in self:
        book.order_count = len(book.order_line_ids)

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

#### 2. Declaración en la Vista XML (`library_book_views.xml`)

Dentro de la etiqueta `<sheet>`, situamos el `button_box` antes del título:

```xml
<sheet>
    <div class="oe_button_box" name="button_box">
        <button class="oe_stat_button" 
                type="object" 
                name="action_view_orders" 
                icon="fa-shopping-cart">
            <field name="order_count" widget="statinfo" string="Ventas"/>
        </button>
    </div>
    <!-- ... título y resto de campos ... -->
</sheet>
```

#### 3. Smart Button en Autores (`library_author_views.xml`)

De igual forma, en la ficha del autor incorporamos un botón estadístico para navegar directamente hacia todas sus obras registradas:

```xml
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
    **Qué debe mostrar la imagen:** Ficha de un autor con el botón "Libros" en la esquina superior derecha indicando la cifra de obras, y la ventana resultante tras pulsar el botón.

!!! example "Reto interactivo para el alumno: Navegación Cruzada"
    1. Accede a **GestiLibro → Ventas → Pedidos** y crea un nuevo pedido en estado borrador.
    2. Agrega una línea con el libro *"Don Quijote de la Mancha"*, pon cantidad `2` y guarda el pedido.
    3. Accede al catálogo de libros y abre *"Don Quijote de la Mancha"*.
    4. 👉 **Tu turno:** Comprueba el Stat Button superior derecho: ¿figura el número `1` junto a "Ventas"? Haz clic sobre el botón. ¿Te redirige automáticamente a la lista filtrada con el pedido recién creado?

---

### Paso 4: Vistas Kanban en Odoo 18 con Plantillas QWeb

La vista **Kanban** organiza la información en tarjetas visuales distribuidas en columnas según un campo de agrupación (en nuestro caso, el `state` del libro: *Disponible*, *Agotado*, *Descatalogado*).

#### Sintaxis Oficial de Kanban en Odoo 18

En Odoo 18 se utiliza la arquitectura moderna de plantillas QWeb:

- La tarjeta principal se define con `<t t-name="card">` (en lugar de la etiqueta obsoleta `kanban-box` de Odoo 16 e inferiores).
- Se divide semánticamente en `<aside>` (para la imagen de portada) y `<main>` (para el contenido textual).
- Se incorpora la barra interactiva `<progressbar>`.
- Se implementa el selector de color (`oe_kanban_colorpicker`).

```xml
<record id="view_library_book_kanban" model="ir.ui.view">
    <field name="name">library.book.kanban</field>
    <field name="model">library.book</field>
    <field name="arch" type="xml">
        <kanban sample="1" default_group_by="state">
            <!-- Campos requeridos en memoria para la plantilla QWeb -->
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
            
            <!-- Barra de progreso superior por estado -->
            <progressbar field="state" colors='{"available": "success", "sold_out": "warning", "discontinued": "danger"}'/>
            
            <templates>
                <t t-name="card" class="row g-0">
                    <!-- Columna izquierda: Portada del libro -->
                    <aside class="col-3 text-center pe-2">
                        <field name="cover_image" widget="image" options="{'img_class': 'o_image_64_contain mw-100'}" alt="Portada"/>
                    </aside>
                    
                    <!-- Columna derecha: Información principal y acciones -->
                    <main class="col-9 ps-1">
                        <div class="d-flex align-items-center justify-content-between mb-1">
                            <div class="d-flex align-items-center">
                                <field name="is_favorite" widget="boolean_favorite" nolabel="1" class="me-1"/>
                                <field name="priority" widget="priority" nolabel="1"/>
                            </div>
                            <!-- Menú contextual de tres puntos -->
                            <div class="o_dropdown_kanban dropdown">
                                <a class="dropdown-toggle btn" role="button" data-bs-toggle="dropdown" href="#" aria-label="Menú">
                                    <span class="fa fa-ellipsis-v"/>
                                </a>
                                <div class="dropdown-menu" role="menu">
                                    <a role="menuitem" type="edit" class="dropdown-item">Editar</a>
                                    <a role="menuitem" type="delete" class="dropdown-item">Eliminar</a>
                                    <ul class="oe_kanban_colorpicker" data-field="color"/>
                                </div>
                            </div>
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
                            <field name="state" 
                                   widget="badge" 
                                   decoration-success="state == 'available'" 
                                   decoration-warning="state == 'sold_out'" 
                                   decoration-danger="state == 'discontinued'"/>
                        </div>
                    </main>
                </t>
            </templates>
        </kanban>
    </field>
</record>
```

#### Activación en la Acción de Ventana

Para que Odoo muestre la vista Kanban como vista por defecto al entrar en el menú, actualizamos `view_mode` en `action_library_book`:

```xml
<record id="action_library_book" model="ir.actions.act_window">
    <field name="name">Catálogo de Libros</field>
    <field name="res_model">library.book</field>
    <field name="view_mode">kanban,list,form</field>
    <field name="context">{'search_default_filter_available': 1}</field>
</record>
```

![Vista Kanban de libros en Odoo 18 agrupada por columnas de estado](assets/images/ud05_13_vista_kanban_libros.png "Tarjetas Kanban con portadas, autores, precios y barra de progreso")

!!! tip "Captura requerida: `assets/images/ud05_13_vista_kanban_libros.png`"
    **Qué debe mostrar la imagen:** Pantalla principal de Libros en modo Kanban, organizada en tres columnas según el estado (*Disponible*, *Agotado*, *Descatalogado*), con tarjetas que muestren portadas, badges de estado y selector de color.

!!! example "Reto interactivo para el alumno: Drag & Drop en Kanban"
    1. Asegúrate de tener al menos dos o tres libros creados en tu catálogo.
    2. Sube una imagen de portada a uno de ellos (puedes usar cualquier imagen `.png` o `.jpg` pequeña).
    3. Accede al menú **GestiLibro → Libros** en vista Kanban.
    4. 👉 **Tu turno:** Arrastra una tarjeta desde la columna **Disponible** hasta la columna **Agotado**. Abre a continuación la ficha de ese libro: ¿ha cambiado automáticamente su estado en el desplegable y en la barra superior `statusbar`?

---

## 4. Ciclo de Despliegue y Verificación Técnica

Al introducir nuevos campos en los modelos y modificar las vistas XML, reinicia el contenedor y actualiza el módulo:

```bash
docker restart gestilibro_odoo18
docker exec -it gestilibro_odoo18 odoo -d moduls_developer --db_host=db --db_user=odoo --db_password=odoo -u library --stop-after-init
```

Comprobación en el navegador:

1. Accede a `http://localhost:8069` en modo desarrollador (`?debug=1`).
2. Entra en **GestiLibro → Libros**.
3. En la esquina superior derecha verás los tres selectores de vista: **Kanban**, **Lista** y **Formulario**.
4. Haz clic en el icono de Kanban y comprueba el agrupamiento por columnas y la barra de progreso.

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`Field 'color' does not exist in model 'library.book'`** | Se ha añadido el colorpicker al Kanban pero se olvidó declarar `color = fields.Integer()` en Python. | Añade el campo entero `color` en el modelo Python y actualiza el módulo con `-u library`. |
| **La vista Kanban no aparece como primera opción** | En la acción `ir.actions.act_window`, `view_mode` sigue configurado como `list,form` o `kanban` está en segunda posición. | Modifica el valor a `<field name="view_mode">kanban,list,form</field>`. |
| **`ValueError: Unknown widget 'kanban-box'`** | Se ha copiado una plantilla de tutoriales antiguos de Odoo 15 o inferior. | En Odoo 17 y 18 se utiliza obligatoriamente `<t t-name="card">`. |
| **El precio no muestra el símbolo de la moneda (€)** | Falta el atributo `options="{'currency_field': 'currency_id'}"` o el campo `currency_id` no está presente en la vista. | Asegúrate de tener `<field name="currency_id" invisible="1"/>` en la vista antes de usar `widget="monetary"`. |
| **El Stat Button no navega al hacer clic** | El método Python no devuelve un diccionario de acción válido (`'type': 'ir.actions.act_window'`) o lanza excepción. | Verifica que el método use `self.ensure_one()` y retorne un diccionario con `res_model`, `view_mode` y `domain`. |

---

## 6. Mini-Retos de Ampliación de Fin de Bloque

Aplica los conocimientos de UX y vistas avanzadas resolviendo los siguientes retos:

1. **Filtro Rápido de Obras Destacadas:** En la vista de búsqueda de libros (`view_library_book_search`), añade un filtro predeterminado o accesible para filtrar únicamente aquellos libros que tengan prioridad alta o máxima (`priority in ('2', '3')`).
2. **Stat Button de Pedidos en Tiendas:** En el modelo de tiendas físicas (`library.store`), añade un botón estadístico que calcule cuántos pedidos de venta se han despachado en esa tienda (`order_ids`) y permita abrirlos directamente desde la ficha de la sucursal.
3. **Insignia de Alerta de Stock en Kanban:** En la plantilla QWeb de la tarjeta Kanban, añade una etiqueta de alerta en color rojo si el `total_stock` del libro es igual a `0`.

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
       En `views/library_store_views.xml` (dentro de `<sheet>`):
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
    
    3. En la tarjeta Kanban de libros (`<templates><t t-name="card">`), dentro del contenedor `<main>`:
       ```xml
       <span t-if="record.total_stock.raw_value == 0" class="badge bg-danger ms-2">
           ¡Sin Stock!
       </span>
       ```

---

## 7. Referencias Oficiales

- [Odoo 18 Developer Documentation - Chapter 11: Play With The Views](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/11_sprindiv.html)
- [Odoo 18 Developer Documentation - Chapter 14: A Brief History Of The Kanban View](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/14_other_views.html)
- [Odoo 18 User Interface Reference: Web Client Widgets](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/views.html#kanban)
- [Bootstrap 5 Documentation in Odoo Client](https://getbootstrap.com/docs/5.1/getting-started/introduction/)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 4

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_13_vista_kanban_libros.png` | Vista Kanban de libros agrupada en columnas por estado, mostrando portadas y barra de progreso superior. |
| `assets/images/ud05_14_smart_buttons_estadisticas.png` | Ficha de autor o libro con Stat Button en la cabecera mostrando el contador y la navegación contextual. |
| `assets/images/ud05_15_widgets_modernos_priority_badge.png` | Formulario mostrando estrellas interactivas de prioridad, moneda oficial (€) y botones de conmutación. |
| `assets/images/ud05_16_reordenacion_drag_and_drop_sequence.png` | Vista de lista mostrando el controlador de arrastrar y soltar (`handle`) para modificar el orden de las filas. |
