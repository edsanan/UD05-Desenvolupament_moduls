# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError


class LibraryOrder(models.Model):
    """Modelo para registrar las ventas y pedidos en las librerías."""
    _name = 'library.order'
    _description = 'Pedido de Venta de Libros'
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
    )
    store_id = fields.Many2one(
        comodel_name='library.store',
        string='Tienda de Venta',
        required=True,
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

    @api.depends('order_line_ids.price_subtotal')
    def _compute_amount_total(self):
        for order in self:
            order.amount_total = sum(line.price_subtotal for line in order.order_line_ids)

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

    def action_cancel(self):
        """Cancela el pedido y restaura el stock si ya estaba confirmado."""
        for order in self:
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
        """Autocompleta el precio unitario y advierte si el libro está agotado."""
        if self.book_id:
            self.price_unit = self.book_id.list_price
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
