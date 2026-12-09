# Bloque 5: Herencia de Modelos/Vistas e Integración con Facturación (Odoo 18)

---

## 1. Escenario y Objetivo de Negocio

Hasta el Bloque 4 hemos construido **GestiLibro** como una aplicación completa pero aislada. Sin embargo, el verdadero poder de un ERP como Odoo reside en la **extensibilidad sin romper el núcleo** y en la **integración entre módulos**:

- **Nunca debemos modificar el código fuente original de Odoo.** Si editáramos los archivos internos de `base` o `account`, perderíamos los cambios al actualizar el servidor. En su lugar, utilizamos el sistema de **herencia** (`_inherit` en Python y `<xpath>` en XML).
- **Fidelización de Clientes (`res.partner`):** Queremos aprovechar la libreta estándar de **Contactos** de Odoo para marcar qué clientes pertenecen al club de socios de GestiLibro, asignarles un carnet, consultar su gasto acumulado y aplicarles un **10% de descuento automático** al comprar libros.
- **Trazabilidad mediante Chatter (`mail.thread`):** Todo pedido de venta debe registrar automáticamente qué usuario cambió su estado, asignó un cliente o generó una factura.
- **Facturación Oficial (`account.move`):** Un pedido confirmado en GestiLibro no debe quedarse en un registro interno: debe poder generar una **factura de cliente real** en el módulo de Contabilidad/Facturación de Odoo, transfiriendo sus líneas, cantidades, precios y descuentos.

```mermaid
flowchart LR
    A["res.partner (Módulo base)"] -.->|"_inherit + xpath"| B["Socio GestiLibro (Carnet y Compras)"]
    B -->|"Cliente con 10% dto."| C["library.order (Con Chatter mail.thread)"]
    C -->|"action_create_invoice()"| D["account.move (Módulo account)"]
    D -.->|"Smart Button: Ver Factura"| C
```

---

## 2. Mapa de Ficheros del Bloque 5

Declararemos las nuevas dependencias (`mail` y `account`) y añadiremos la extensión de contactos junto a la integración contable:

```text
code/gestilibro/
├── __manifest__.py              # Añade dependencias 'mail' y 'account' + res_partner_views.xml
├── models/
│   ├── __init__.py              # Importa el nuevo fichero res_partner.py
│   ├── res_partner.py           # Herencia clásica (_inherit = 'res.partner')
│   └── library_order.py         # Mixin mail.thread, sobrescritura unlink() y facturación account.move
└── views/
    ├── res_partner_views.xml    # Herencia XML con <xpath> sobre base.view_partner_form y search
    └── library_order_views.xml  # Botón Generar Factura, Smart Button Ver Factura y <chatter/>
```

---

## 3. Desarrollo Guiado Paso a Paso

---

### Paso 1: Declaración de Dependencias en `__manifest__.py`

Para heredar de `mail.thread` (Chatter) y crear facturas en `account.move` (Contabilidad/Facturación), debemos indicar explícitamente estas dependencias en el manifiesto. Esto garantiza que Odoo cargue los modelos de `mail` y `account` **antes** de inicializar nuestro módulo:

```python title="code/gestilibro/__manifest__.py"
    'depends': [
        'base',
        'mail',
        'account',
    ],
    'data': [
        'security/res_groups.xml',
        'security/ir.model.access.csv',
        'data/library_sequence_data.xml',
        'views/library_book_views.xml',
        'views/library_author_views.xml',
        'views/library_publisher_views.xml',
        'views/library_store_views.xml',
        'views/library_order_views.xml',
        'views/res_partner_views.xml',
        'views/library_menus.xml',
    ],
```

---

### Paso 2: Herencia de Modelos en Python (`_inherit`, Mixins y `super()`)

En Odoo existen tres mecanismos principales de herencia a nivel de modelo ORM:

| Mecanismo | Sintaxis en Clase Python | Efecto en PostgreSQL y ORM | Uso Principal |
| :--- | :--- | :--- | :--- |
| **Herencia Clásica (Extensión)** | `_inherit = 'res.partner'` *(sin `_name`)* | **No crea tabla nueva.** Añade nuevas columnas y métodos directamente a la tabla `res_partner` existente. | Extender contactos, productos o facturas con campos propios de tu negocio. |
| **Herencia Mixin (Múltiple)** | `_name = 'library.order'` + `_inherit = ['mail.thread', 'mail.activity.mixin']` | Mezcla comportamientos transversales (mensajería, actividades, auditoría) en tu propio modelo. | Incorporar el Chatter y el seguimiento automático (`tracking=True`) en modelos propios. |
| **Herencia de Prototipo** | `_name = 'nuevo.modelo'` + `_inherit = 'modelo.base'` | **Crea una tabla nueva** copiando todos los campos y métodos del modelo original. | Reutilizar la estructura de otro modelo de forma independiente. |

#### 2.1. Extensión del Modelo Estándar `res.partner`

Creamos `code/gestilibro/models/res_partner.py` utilizando herencia clásica (`_inherit = 'res.partner'`) para añadir la ficha de socio lector y el cálculo del importe total comprado en GestiLibro:

```python title="code/gestilibro/models/res_partner.py"
# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResPartner(models.Model):
    """Extensión del modelo estándar res.partner para socios lectores de GestiLibro."""
    _inherit = 'res.partner'

    is_library_member = fields.Boolean(
        string='Socio de GestiLibro',
        default=False,
        help='Indica si este cliente pertenece al club de lectores (10% de descuento automático)',
    )
    member_code = fields.Char(
        string='Nº de Carnet de Socio',
        copy=False,
        help='Código identificativo del carnet de socio de la librería',
    )
    favorite_genre = fields.Selection(
        selection=[
            ('fiction', 'Ficción'),
            ('non_fiction', 'No Ficción'),
            ('children', 'Infantil y Juvenil'),
            ('comic', 'Cómic y Manga'),
            ('technical', 'Técnico y Universitario'),
            ('other', 'Otros'),
        ],
        string='Género Favorito',
        help='Género literario preferido del lector para recomendaciones comerciales',
    )
    library_order_ids = fields.One2many(
        comodel_name='library.order',
        inverse_name='partner_id',
        string='Pedidos de GestiLibro',
    )
    library_order_count = fields.Integer(
        string='Nº Pedidos Librería',
        compute='_compute_library_order_stats',
    )
    library_total_spent = fields.Monetary(
        string='Total Comprado en Librería',
        compute='_compute_library_order_stats',
        currency_field='currency_id',
        help='Importe acumulado de pedidos confirmados o facturados de este cliente',
    )

    _sql_constraints = [
        ('unique_member_code', 'unique(member_code)', 'Ya existe otro socio registrado con este número de carnet.'),
    ]

    @api.depends('library_order_ids.state', 'library_order_ids.amount_total')
    def _compute_library_order_stats(self):
        for partner in self:
            valid_orders = partner.library_order_ids.filtered(
                lambda o: o.state in ('confirmed', 'invoiced')
            )
            partner.library_order_count = len(partner.library_order_ids)
            partner.library_total_spent = sum(valid_orders.mapped('amount_total'))

    def action_view_library_orders(self):
        """Abre los pedidos de venta de GestiLibro asociados a este cliente."""
        self.ensure_one()
        return {
            'name': f'Pedidos de {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'library.order',
            'view_mode': 'list,form',
            'domain': [('partner_id', '=', self.id)],
            'context': {'default_partner_id': self.id},
        }
```

Recuerda importar el archivo en `code/gestilibro/models/__init__.py`:

```python title="code/gestilibro/models/__init__.py"
from . import res_partner
```

#### 2.2. Mixin `mail.thread` y Sobrescritura de Métodos CRUD con `super()`

En `code/gestilibro/models/library_order.py` incorporamos dos patrones avanzados del ORM:

1. **Mixin de Chatter (`mail.thread`):** Al añadir `_inherit = ['mail.thread', 'mail.activity.mixin']`, podemos marcar los campos críticos con `tracking=True` para que Odoo guarde un historial inmutable de quién y cuándo modificó cada valor.
2. **Sobrescritura de `unlink()` con `super()`:** Podemos interceptar los métodos CRUD nativos (`create`, `write`, `unlink`) para aplicar reglas de integridad antes de delegar la operación real a la clase padre mediante `super()`.

```python title="code/gestilibro/models/library_order.py"
class LibraryOrder(models.Model):
    _name = 'library.order'
    _description = 'Pedido de Venta de Libros'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_order desc, id desc'

    # Campos con seguimiento automático en el Chatter
    partner_id = fields.Many2one('res.partner', string='Cliente', required=True, tracking=True)
    store_id = fields.Many2one('library.store', string='Tienda de Venta', required=True, tracking=True)
    state = fields.Selection(..., tracking=True)

    def unlink(self):
        """Sobrescritura CRUD: impide eliminar pedidos confirmados o facturados."""
        for order in self:
            if order.state in ('confirmed', 'invoiced'):
                raise UserError(
                    f'No se puede eliminar el pedido "{order.name}" porque ya está en estado '
                    f'"{dict(self._fields["state"].selection).get(order.state)}". '
                    'Debes cancelarlo antes o conservarlo por trazabilidad contable.'
                )
        return super().unlink()
```

!!! warning "Nunca olvides retornar `super()`"
    Cuando sobrescribas `create()`, `write()` o `unlink()`, **debes llamar siempre a `super()` y devolver su resultado**. Si olvidas `return super().unlink()`, el registro nunca se borrará de PostgreSQL aunque no salte ningún error.

---

### ✍️ Tu turno: Ejercicio Guiado 5.1 (Protección de Borrado con `super()`)

!!! example "Reto interactivo para el alumno"
    1. Revisa en `code/gestilibro/models/library_order.py` el método `unlink()` y los atributos `tracking=True`.
    2. Accede a **GestiLibro → Ventas → Pedidos de Venta** y selecciona un pedido que esté en estado **Confirmado** (o confirma uno nuevo).
    3. Intenta eliminarlo desde el menú superior de engranaje (**Acción → Suprimir**).
    4. 👉 **Comprobación práctica:** ¿Bloquea Odoo el borrado mostrando el mensaje de `UserError`? Ahora crea un pedido nuevo en estado **Presupuesto**, guárdalo y prueba a suprimirlo: en ese estado sí debe permitir eliminarlo llamando a `super().unlink()`.

---

### Paso 3: Herencia de Vistas XML mediante `<xpath>`

Para mostrar nuestros nuevos campos de socio dentro de la pantalla estándar de **Contactos** de Odoo, no reescribimos toda la vista de `res.partner`. En su lugar, creamos una **vista heredada** que referencia el identificador XML original mediante `inherit_id` y localiza el punto exacto de inserción con expresiones **XPath**.

#### Posiciones disponibles en `<xpath expr="..." position="...">`

- `inside`: inserta el contenido **al final del interior** de la etiqueta localizada (ideal para añadir una `<page>` nueva en `<notebook>` o un botón en `oe_button_box`).
- `after`: inserta los elementos **justo después** del nodo seleccionado.
- `before`: inserta los elementos **justo antes** del nodo seleccionado.
- `replace`: **sustituye** completamente el nodo original por el contenido nuevo *(usar con precaución para no romper módulos de terceros)*.
- `attributes`: modifica atributos XML (`invisible`, `readonly`, `string`, `class`) del nodo seleccionado sin reescribirlo.

Creamos el fichero `code/gestilibro/views/res_partner_views.xml` heredando tanto el formulario (`base.view_partner_form`) como la vista de búsqueda (`base.view_res_partner_filter`):

```xml title="code/gestilibro/views/res_partner_views.xml"
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 1. Herencia de la vista formulario de Contactos -->
    <record id="view_partner_form_gestilibro" model="ir.ui.view">
        <field name="name">res.partner.form.gestilibro</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_partner_form"/>
        <field name="arch" type="xml">
            <!-- Inyectar Stat Button en la botonera superior -->
            <xpath expr="//div[@name='button_box']" position="inside">
                <button class="oe_stat_button"
                        type="object"
                        name="action_view_library_orders"
                        icon="fa-book"
                        invisible="not is_library_member and library_order_count == 0">
                    <field name="library_order_count" widget="statinfo" string="Pedidos Librería"/>
                </button>
            </xpath>

            <!-- Inyectar pestaña propia de GestiLibro en el <notebook> -->
            <xpath expr="//notebook" position="inside">
                <page name="gestilibro" string="GestiLibro">
                    <group>
                        <group string="Fidelización y Club de Lectores">
                            <field name="is_library_member" widget="boolean_toggle"/>
                            <field name="member_code"
                                   placeholder="Ej. SOC-2026-001"
                                   invisible="not is_library_member"
                                   required="is_library_member"/>
                            <field name="favorite_genre" invisible="not is_library_member"/>
                        </group>
                        <group string="Resumen de Compras">
                            <field name="library_total_spent" readonly="1"/>
                        </group>
                    </group>
                    <field name="library_order_ids" readonly="1">
                        <list>
                            <field name="name"/>
                            <field name="store_id"/>
                            <field name="date_order"/>
                            <field name="amount_total"/>
                            <field name="state" widget="badge"/>
                        </list>
                    </field>
                </page>
            </xpath>
        </field>
    </record>

    <!-- 2. Herencia de la vista de búsqueda de Contactos -->
    <record id="view_partner_search_gestilibro" model="ir.ui.view">
        <field name="name">res.partner.search.gestilibro</field>
        <field name="model">res.partner</field>
        <field name="inherit_id" ref="base.view_res_partner_filter"/>
        <field name="arch" type="xml">
            <xpath expr="//filter[@name='type_company']" position="after">
                <separator/>
                <filter string="Socios GestiLibro"
                        name="filter_library_members"
                        domain="[('is_library_member', '=', True)]"/>
            </xpath>
        </field>
    </record>
</odoo>
```

![Pestaña GestiLibro inyectada en Contactos mediante XPath](assets/images/ud05_17_herencia_res_partner_pestana.png "Vista formulario de res.partner extendida con pestaña GestiLibro y Stat Button")

!!! tip "Captura requerida: `assets/images/ud05_17_herencia_res_partner_pestana.png`"
    **Qué debe mostrar la imagen:** Ficha de un contacto en la aplicación Contactos mostrando la nueva pestaña **GestiLibro**, el interruptor de socio activado, el código de carnet y el Stat Button **Pedidos Librería** arriba a la derecha.

![Filtro heredado Socios GestiLibro en la barra de búsqueda de Contactos](assets/images/ud05_18_filtro_socios_contactos.png "Filtro Socios GestiLibro añadido a base.view_res_partner_filter mediante XPath")

!!! tip "Captura requerida: `assets/images/ud05_18_filtro_socios_contactos.png`"
    **Qué debe mostrar la imagen:** Barra de búsqueda desplegada en Contactos mostrando la opción **Socios GestiLibro** filtrando únicamente a los miembros del club de lectores.

---

### ✍️ Tu turno: Ejercicio Guiado 5.2 (Alta de Socio y Descuento Automático)

!!! example "Reto interactivo para el alumno"
    1. Abre la aplicación estándar **Contactos** de Odoo (o haz clic en el icono de enlace externo junto al cliente desde un pedido).
    2. Abre cualquier contacto existente (o crea uno nuevo) y entra en la nueva pestaña **GestiLibro**.
    3. Activa el interruptor **Socio de GestiLibro**: observa cómo aparecen dinámicamente los campos **Nº de Carnet de Socio** (obligatorio) y **Género Favorito**. Introduce `SOC-2026-001` y guarda.
    4. Ahora ve a **GestiLibro → Ventas → Pedidos de Venta**, pulsa **Nuevo**, elige ese cliente socio, selecciona una tienda física y agrega un libro en las líneas.
    5. 👉 **Comprobación práctica:** Observa el campo **% Descuento** al elegir el libro: gracias a la conexión entre el modelo heredado (`res.partner`) y el `@api.onchange('book_id')`, ¿se ha aplicado automáticamente un **10%** de descuento? Prueba también el nuevo filtro **Socios GestiLibro** en la barra de búsqueda de Contactos.

---

### Paso 4: Integración Inter-Módulos y Facturación con `account.move`

El módulo oficial `account` de Odoo gestiona toda la contabilidad y facturación sobre un modelo unificado llamado **`account.move`**. El tipo de documento se controla mediante el campo `move_type`:

- `'out_invoice'`: Factura de cliente (venta).
- `'out_refund'`: Factura rectificativa / abono de cliente.
- `'in_invoice'`: Factura de proveedor (compra).
- `'entry'`: Asiento contable general.

#### 4.1. Uso de `Command.create()` en Odoo 18

Para crear las líneas de factura (`invoice_line_ids`) dentro de una llamada a `create()`, Odoo 18 promueve el uso de la clase **`odoo.Command`** en lugar de las antiguas tuplas numéricas crípticas `(0, 0, {...})`:

- `Command.create(vals)` *(antes `(0, 0, vals)`)*: crea un nuevo registro hijo vinculado.
- `Command.update(id, vals)` *(antes `(1, id, vals)`)*: actualiza un registro hijo existente.
- `Command.delete(id)` *(antes `(2, id, 0)`)*: elimina un registro hijo de la base de datos.
- `Command.link(id)` *(antes `(4, id, 0)`)*: vincula un registro existente en relaciones `Many2many`.

#### 4.2. Implementación de la Facturación en `library_order.py`

Añadimos la relación hacia la factura generada y el método `action_create_invoice()` en `code/gestilibro/models/library_order.py`:

```python title="code/gestilibro/models/library_order.py"
from markupsafe import Markup
from odoo import models, fields, api, Command
from odoo.exceptions import UserError, ValidationError

# Dentro de class LibraryOrder:
invoice_id = fields.Many2one(
    comodel_name='account.move',
    string='Factura Generada',
    readonly=True,
    copy=False,
    tracking=True,
    help='Factura de cliente creada en el módulo de Contabilidad/Facturación',
)
invoice_state = fields.Selection(
    related='invoice_id.state',
    string='Estado de Factura',
    readonly=True,
)

def action_create_invoice(self):
    """Genera una factura de cliente (account.move) a partir del pedido confirmado."""
    self.ensure_one()
    if self.state != 'confirmed':
        raise UserError('Solo se pueden facturar pedidos que se encuentren en estado Confirmado.')
    if self.invoice_id:
        raise UserError(f'Este pedido ya tiene asociada la factura {self.invoice_id.display_name}.')
    if not self.order_line_ids:
        raise UserError('El pedido no contiene líneas para facturar.')

    invoice_lines = [
        Command.create({
            'name': f'[{line.book_id.isbn or "SIN-ISBN"}] {line.book_id.name}',
            'quantity': line.quantity,
            'price_unit': line.price_unit,
            'discount': line.discount,
        })
        for line in self.order_line_ids
    ]

    invoice = self.env['account.move'].sudo().create({
        'move_type': 'out_invoice',
        'partner_id': self.partner_id.id,
        'invoice_origin': self.name,
        'invoice_line_ids': invoice_lines,
    })

    self.invoice_id = invoice
    self.state = 'invoiced'
    self.message_post(
        body=Markup(
            f'Se ha generado la factura en borrador <b>{invoice.display_name}</b> '
            f'por importe de <b>{self.amount_total:.2f} €</b>.'
        )
    )

    return self.action_view_invoice()

def action_view_invoice(self):
    """Abre el formulario de la factura vinculada a este pedido."""
    self.ensure_one()
    if not self.invoice_id:
        raise UserError('Este pedido todavía no tiene ninguna factura asociada.')
    return {
        'name': 'Factura de Cliente',
        'type': 'ir.actions.act_window',
        'res_model': 'account.move',
        'res_id': self.invoice_id.id,
        'view_mode': 'form',
    }
```

!!! info "Uso responsable de `.sudo()` en integraciones"
    Un dependiente de la librería (grupo `Vendedor`) suele tener permiso para confirmar y facturar pedidos en GestiLibro, pero no tiene por qué tener permisos completos de Contable sobre el diario de facturas. Usar `.sudo()` de forma **puntual y controlada** exclusivamente sobre la llamada `.create()` permite delegar la generación del borrador contable de manera segura, dejando en manos del departamento financiero la posterior confirmación (contabilización) de la factura.

#### 4.3. Botón de Facturación, Smart Button y `<chatter/>` en Odoo 18

En `code/gestilibro/views/library_order_views.xml` añadimos el botón **Generar Factura**, el Smart Button **Ver Factura** y la etiqueta nativa de Odoo 18 **`<chatter/>`** (que sustituye al bloque verboso `<div class="oe_chatter">...</div>` de versiones anteriores):

```xml title="code/gestilibro/views/library_order_views.xml"
<header>
    <button name="action_confirm" string="Confirmar Pedido" type="object" class="btn-primary" invisible="state != 'draft'"/>
    <button name="action_create_invoice" string="Generar Factura" type="object" class="btn-primary" invisible="state != 'confirmed'"/>
    <button name="action_draft" string="Volver a Borrador" type="object" invisible="state != 'canceled'"/>
    <button name="action_cancel" string="Cancelar Pedido" type="object" class="btn-secondary" invisible="state in ('invoiced', 'canceled')"/>
    <field name="state" widget="statusbar" statusbar_visible="draft,confirmed,invoiced"/>
</header>
<sheet>
    <div class="oe_button_box" name="button_box">
        <button class="oe_stat_button"
                type="object"
                name="action_view_invoice"
                icon="fa-file-text-o"
                invisible="not invoice_id">
            <span class="o_stat_text">Ver Factura</span>
        </button>
    </div>
    <!-- ... campos del pedido ... -->
</sheet>
<!-- Chatter nativo de Odoo 18 -->
<chatter/>
```

![Pedido facturado con botón Ver Factura y trazabilidad en Chatter](assets/images/ud05_19_pedido_facturado_chatter.png "Formulario de pedido en estado Facturado mostrando el Smart Button de factura y el historial del Chatter")

!!! tip "Captura requerida: `assets/images/ud05_19_pedido_facturado_chatter.png`"
    **Qué debe mostrar la imagen:** Formulario de un pedido de venta en estado **Facturado**, con el Smart Button **Ver Factura** arriba, el campo **Factura Generada** relleno y el panel del **Chatter** (a la derecha del formulario en pantallas anchas, o en la parte inferior en pantallas estrechas) registrando los cambios de estado y la creación de la factura.

![Factura de cliente generada automáticamente en el módulo de Contabilidad](assets/images/ud05_20_factura_generada_account_move.png "Factura en borrador dentro de account.move con las líneas y descuentos importados desde GestiLibro")

!!! tip "Captura requerida: `assets/images/ud05_20_factura_generada_account_move.png`"
    **Qué debe mostrar la imagen:** Factura de cliente oficial (`account.move`) recién generada desde GestiLibro mostrando el cliente socio, las líneas de libros, el descuento del 10% (activando la columna opcional *Desc.%*) y el importe total.

---

### ✍️ Tu turno: Ejercicio Guiado 5.3 (Ciclo Completo de Venta a Facturación)

!!! example "Reto interactivo para el alumno"
    1. Ve a **GestiLibro → Ventas → Pedidos de Venta** y crea un **pedido nuevo** seleccionando el cliente que marcaste y guardaste como **Socio de GestiLibro** en el ejercicio anterior (asegúrate de elegir una tienda física con stock disponible y añadir una línea de libro para comprobar el 10% de descuento).
    2. Pulsa **Confirmar Pedido**: comprueba en el panel del **Chatter** (ubicado a la derecha del formulario en pantallas anchas, bajo los botones *Enviar mensaje / Registrar una nota / Actividades*) cómo aparece automáticamente el registro `Presupuesto → Confirmado`.
    3. Ahora pulsa el nuevo botón azul **Generar Factura**.
    4. 👉 **Comprobación práctica (en la factura generada):** Comprueba que Odoo abre directamente la factura en borrador dentro del módulo de **Facturación** con las líneas de los libros, el ISBN y el importe con el 10% aplicado. *(Nota: en la tabla de líneas de factura de Odoo 18 la columna **Desc.%** viene oculta por defecto con `optional="hide"`; pulsa el icono de selector de columnas en la esquina superior derecha de la tabla de líneas y marca **Desc.%** para verla explícitamente).*
    5. Pulsa **Confirmar** dentro de la factura para contabilizarla (recibirá su número oficial, ej. `INV/2026/00001`).
    6. Vuelve a tu pedido en **GestiLibro → Ventas → Pedidos de Venta**: ¿ha cambiado el badge **Estado de Factura** a **Publicado**? ¿Aparece el gasto total actualizado en la pestaña **GestiLibro** de la ficha del cliente en Contactos?

---

### Paso 5: Buenas Prácticas de Desarrollo en Odoo 18

Al diseñar módulos empresariales que conviven con el ecosistema oficial de Odoo, sigue siempre estas directrices profesionales (Capítulo 15 de la documentación oficial):

1. **No modificar nunca los addons estándar:** cualquier personalización sobre `base`, `account`, `sale` o `stock` debe hacerse siempre mediante módulos propios con `_inherit` y `<xpath>`.
2. **Usar `Command` en lugar de tuplas mágicas:** emplea `Command.create()`, `Command.link()`, `Command.unlink()` en vez de `(0, 0, ...)`, `(4, id, 0)` o `(3, id, 0)` para mejorar la legibilidad y evitar errores.
3. **Evitar consultas SQL directas (`cr.execute`):** trabaja siempre a través del ORM (`search`, `browse`, `create`, `write`, `mapped`, `filtered`) para respetar permisos, caché, campos calculados y validaciones.
4. **Controlar el alcance de `.sudo()`:** nunca apliques `.sudo()` de forma indiscriminada sobre todo un método; limítalo únicamente a la operación concreta que requiere elevar privilegios.
5. **Seguir convenciones de nomenclatura estrictas:**
    - Clases Python en `PascalCase` (`LibraryOrder`), pero nombres técnicos de modelos (`_name`) siempre en minúsculas con puntos (`library.order`).
    - Campos, métodos y ficheros en `snake_case`.
    - Campos relacionales terminados en `_id` (`Many2one`) o `_ids` (`One2many` y `Many2many`).
6. **Registrar trazabilidad en documentos críticos:** heredar de `mail.thread` y usar `<chatter/>` con `tracking=True` aporta auditoría nativa sin esfuerzo.

---

## 4. Ciclo de Despliegue y Verificación Técnica

Al haber añadido nuevas dependencias (`mail`, `account`), un nuevo fichero Python (`res_partner.py`) y nuevas vistas heredadas (`res_partner_views.xml`), reinicia el contenedor y actualiza el módulo:

```bash
docker restart gestilibro_odoo18
docker exec -it gestilibro_odoo18 odoo -d moduls_developer --db_host=db --db_user=odoo --db_password=odoo -u library --stop-after-init
```

Comprobación de columnas añadidas por herencia en la tabla `res_partner` de PostgreSQL:

```bash
docker exec -it gestilibro_db psql -U odoo -d moduls_developer -c "\d res_partner" | grep -E "is_library_member|member_code|favorite_genre"
```

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`ParseError: Element '<xpath expr="...">' cannot be located in parent view`** | La expresión XPath apunta a un nombre de campo o contenedor que no existe en `inherit_id` (o se usó la vista padre equivocada). | Activa `?debug=1`, abre la vista original → icono del insecto → **Editar vista: Formulario** y verifica el `name` exacto del nodo destino. |
| **`KeyError: 'account.move'`** | Olvidaste añadir `'account'` en la lista `'depends'` de `__manifest__.py` (o el módulo `account` no está instalado). | Añade `'account'` en `'depends'` y actualiza el módulo. |
| **`Field 'message_ids' does not exist` al añadir `<chatter/>`** | Se colocó `<chatter/>` en el XML pero se olvidó añadir `'mail'` en `'depends'` o `_inherit = ['mail.thread', 'mail.activity.mixin']` en el modelo Python. | Declara `'mail'` en `__manifest__.py`, hereda de `mail.thread` en Python y reinicia el contenedor Docker. |
| **Error al facturar: `No se ha encontrado ningún diario de ventas`** | La compañía activa en Odoo no tiene configurado un plan contable o un diario de tipo *Ventas* (`sale`). | Entra en **Facturación → Configuración → Diarios** y comprueba que existe un diario de tipo *Ventas* (`Facturas de cliente`). |
| **En el Chatter aparecen literales las etiquetas `<b>...</b>`** | Por seguridad contra XSS, `message_post(body=...)` escapa cadenas `str` normales. | Envuelve el contenido HTML con `from markupsafe import Markup` y pasa `body=Markup(...)`. |
| **El registro no se borra al sobrescribir `unlink()`** | Faltó escribir `return super().unlink()` al final del método sobrescrito. | Asegúrate de delegar siempre la ejecución al método padre con `return super().unlink()`. |

---

## 6. Mini-Retos de Ampliación de Fin de Bloque

Consolida el dominio de la herencia y la integración contable con estos tres retos:

1. **Bloqueo de Cancelación de Pedidos Facturados:** En `library.order`, modifica `action_cancel()` para que lance un `UserError` si alguien intenta cancelar un pedido que ya está en estado `'invoiced'`.
2. **Descuento Automático del 10% a Socios:** En `library.order.line`, amplía `_onchange_book_id()` para comprobar si `self.order_id.partner_id.is_library_member` es `True` y, en ese caso, asignar automáticamente `self.discount = 10.0` (si el descuento estaba a `0.0`).
3. **Filtro "Socios GestiLibro" en Contactos:** Hereda de `base.view_res_partner_filter` en `views/res_partner_views.xml` para inyectar un filtro rápido que muestre solo los contactos con `is_library_member = True`.

??? success "Solución a los Mini-Retos del Bloque 5"
    1. En `models/library_order.py` (`action_cancel`):
       ```python
       def action_cancel(self):
           for order in self:
               if order.state == 'invoiced':
                   raise UserError(
                       'No es posible cancelar un pedido que ya ha sido facturado. '
                       'Gestiona una factura rectificativa desde el módulo de Facturación.'
                   )
               if order.state == 'confirmed':
                   # ... restauración de stock ...
               order.state = 'canceled'
       ```

    2. En `models/library_order.py` (`LibraryOrderLine._onchange_book_id`):
       ```python
       @api.onchange('book_id')
       def _onchange_book_id(self):
           if self.book_id:
               self.price_unit = self.book_id.list_price
               if self.order_id.partner_id.is_library_member and self.discount == 0.0:
                   self.discount = 10.0
       ```

    3. En `views/res_partner_views.xml`:
       ```xml
       <record id="view_partner_search_gestilibro" model="ir.ui.view">
           <field name="name">res.partner.search.gestilibro</field>
           <field name="model">res.partner</field>
           <field name="inherit_id" ref="base.view_res_partner_filter"/>
           <field name="arch" type="xml">
               <xpath expr="//filter[@name='type_company']" position="after">
                   <separator/>
                   <filter string="Socios GestiLibro"
                           name="filter_library_members"
                           domain="[('is_library_member', '=', True)]"/>
               </xpath>
           </field>
       </record>
       ```

---

## 7. Referencias Oficiales

- [Odoo 18 Developer Documentation - Chapter 12: Inheritance](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/12_inheritance.html)
- [Odoo 18 Developer Documentation - Chapter 13: Interact With Other Modules](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/13_other_module.html)
- [Odoo 18 Developer Documentation - Chapter 15: A Final Word](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/15_final_word.html)
- [Odoo 18 ORM API Reference: Inheritance and Extension](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/orm.html#inheritance-and-extension)
- [Odoo 18 Coding Guidelines](https://www.odoo.com/documentation/18.0/es/contributing/development/coding_guidelines.html)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 5

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_17_herencia_res_partner_pestana.png` | Ficha de contacto en `res.partner` con la pestaña **GestiLibro**, interruptor de socio activado y Stat Button **Pedidos Librería**. |
| `assets/images/ud05_18_filtro_socios_contactos.png` | Barra de búsqueda de Contactos desplegada mostrando el filtro heredado **Socios GestiLibro**. |
| `assets/images/ud05_19_pedido_facturado_chatter.png` | Formulario de `library.order` en estado Facturado con el Smart Button **Ver Factura** y el **Chatter** inferior de Odoo 18. |
| `assets/images/ud05_20_factura_generada_account_move.png` | Factura de cliente oficial (`account.move`) generada desde GestiLibro mostrando líneas, ISBN, descuento del 10% y total. |
