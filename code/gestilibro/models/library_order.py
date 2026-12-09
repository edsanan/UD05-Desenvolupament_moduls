# -*- coding: utf-8 -*-
from markupsafe import Markup
from odoo import models, fields, api, Command
from odoo.exceptions import UserError, ValidationError


class LibraryOrder(models.Model):
    """Modelo para registrar las ventas y pedidos en las librerías."""
    _name = 'library.order'
    _description = 'Pedido de Venta de Libros'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_order desc, id desc'

    name = fields.Char(
        string='Número de Pedido',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: self.env['ir.sequence'].next_by_code('library.order') or 'Nuevo',
    )
    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string='Cliente',
        required=True,
        tracking=True,
    )
    store_id = fields.Many2one(
        comodel_name='library.store',
        string='Tienda de Venta',
        required=True,
        tracking=True,
    )
    date_order = fields.Datetime(
        string='Fecha del Pedido',
        default=fields.Datetime.now,
        required=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Presupuesto'),
            ('confirmed', 'Confirmado'),
            ('invoiced', 'Facturado'),
            ('canceled', 'Cancelado'),
        ],
        string='Estado',
        default='draft',
        required=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id,
    )
    order_line_ids = fields.One2many(
        comodel_name='library.order.line',
        inverse_name='order_id',
        string='Líneas del Pedido',
    )
    amount_total = fields.Float(
        string='Total Pedido (€)',
        compute='_compute_amount_total',
        store=True,
        digits=(10, 2),
    )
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

    @api.depends('order_line_ids.price_subtotal')
    def _compute_amount_total(self):
        for order in self:
            order.amount_total = sum(line.price_subtotal for line in order.order_line_ids)

    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """Aplica el 10% de descuento automático en las líneas si el cliente seleccionado es socio."""
        if self.partner_id and self.partner_id.is_library_member:
            for line in self.order_line_ids:
                if line.discount == 0.0:
                    line.discount = 10.0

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

    def action_confirm(self):
        """Confirma el pedido y descuenta el stock de la tienda asignada."""
        for order in self:
            if not order.order_line_ids:
                raise UserError('No se puede confirmar un pedido sin líneas de venta.')

            # Descontar stock de la tienda correspondiente
            for line in order.order_line_ids:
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

                stock_record.quantity -= line.quantity

            order.state = 'confirmed'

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

    def action_cancel(self):
        """Cancela el pedido y restaura el stock si ya estaba confirmado."""
        for order in self:
            if order.state == 'invoiced':
                raise UserError(
                    'No es posible cancelar un pedido que ya ha sido facturado. '
                    'Gestiona una factura rectificativa desde el módulo de Facturación.'
                )
            if order.state == 'confirmed':
                for line in order.order_line_ids:
                    stock_record = self.env['library.store.stock'].search([
                        ('store_id', '=', order.store_id.id),
                        ('book_id', '=', line.book_id.id),
                    ], limit=1)
                    if stock_record:
                        stock_record.quantity += line.quantity
            order.state = 'canceled'

    def action_draft(self):
        """Devuelve el pedido a estado borrador."""
        for order in self:
            order.state = 'draft'


class LibraryOrderLine(models.Model):
    """Modelo para cada línea de detalle de un pedido."""
    _name = 'library.order.line'
    _description = 'Línea de Detalle del Pedido'
    _order = 'order_id, id'

    order_id = fields.Many2one(
        comodel_name='library.order',
        string='Pedido',
        required=True,
        ondelete='cascade',
    )
    book_id = fields.Many2one(
        comodel_name='library.book',
        string='Libro',
        required=True,
    )
    quantity = fields.Integer(
        string='Cantidad',
        default=1,
        required=True,
    )
    price_unit = fields.Float(
        string='Precio Unitario (€)',
        digits=(10, 2),
        required=True,
    )
    discount = fields.Float(
        string='% Descuento',
        default=0.0,
        help='Porcentaje de descuento comercial aplicado a esta línea (0% a 30%)',
    )
    price_subtotal = fields.Float(
        string='Subtotal (€)',
        compute='_compute_price_subtotal',
        store=True,
        digits=(10, 2),
    )

    _sql_constraints = [
        ('check_positive_qty', 'CHECK(quantity > 0)', 'La cantidad de venta debe ser estrictamente mayor a 0.'),
        ('check_positive_price', 'CHECK(price_unit >= 0)', 'El precio unitario no puede ser negativo.'),
    ]

    @api.onchange('book_id')
    def _onchange_book_id(self):
        """Autocompleta precio, aplica descuento de socio y advierte si el libro está agotado."""
        if self.book_id:
            self.price_unit = self.book_id.list_price
            if self.order_id.partner_id.is_library_member and self.discount == 0.0:
                self.discount = 10.0
            if self.book_id.state == 'sold_out':
                return {
                    'warning': {
                        'title': 'Aviso de Stock',
                        'message': f'El libro "{self.book_id.name}" figura actualmente como AGOTADO en el catálogo.',
                    }
                }

    @api.depends('quantity', 'price_unit', 'discount')
    def _compute_price_subtotal(self):
        for line in self:
            base_price = line.quantity * line.price_unit
            line.price_subtotal = base_price * (1.0 - (line.discount / 100.0))

    @api.constrains('discount')
    def _check_discount(self):
        for line in self:
            if line.discount < 0.0 or line.discount > 30.0:
                raise ValidationError('El descuento permitido debe estar comprendido entre el 0% y el 30%.')
