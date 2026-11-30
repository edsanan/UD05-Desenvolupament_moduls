# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LibraryStore(models.Model):
    """Modelo para las tiendas físicas de la cadena de librerías."""
    _name = 'library.store'
    _description = 'Tienda de la Librería'
    _order = 'name'

    name = fields.Char(
        string='Nombre de la Tienda',
        required=True,
        help='Identificador de la tienda o sucursal (ej. Sucursal Centro)',
    )
    address = fields.Text(
        string='Dirección Completa',
        required=True,
    )
    manager_id = fields.Many2one(
        comodel_name='res.users',
        string='Responsable de Tienda',
        help='Empleado responsable de la gestión de esta sucursal',
    )
    stock_line_ids = fields.One2many(
        comodel_name='library.store.stock',
        inverse_name='store_id',
        string='Existencias en Tienda',
    )
    order_ids = fields.One2many(
        comodel_name='library.order',
        inverse_name='store_id',
        string='Pedidos Realizados',
    )
    total_stock_units = fields.Integer(
        string='Unidades Totales en Stock',
        compute='_compute_total_units',
        store=True,
    )
    order_count = fields.Integer(
        string='Nº de Pedidos',
        compute='_compute_order_count',
    )

    @api.depends('stock_line_ids.quantity')
    def _compute_total_units(self):
        for store in self:
            store.total_stock_units = sum(line.quantity for line in store.stock_line_ids)

    @api.depends('order_ids')
    def _compute_order_count(self):
        for store in self:
            store.order_count = len(store.order_ids)

    def action_view_store_orders(self):
        """Abre los pedidos de venta gestionados en esta tienda."""
        self.ensure_one()
        return {
            'name': f'Pedidos en {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'library.order',
            'view_mode': 'list,form',
            'domain': [('store_id', '=', self.id)],
            'context': {'default_store_id': self.id},
        }


class LibraryStoreStock(models.Model):
    """Modelo intermedio para registrar el stock de cada libro en cada tienda."""
    _name = 'library.store.stock'
    _description = 'Línea de Stock por Tienda'
    _order = 'store_id, book_id'

    store_id = fields.Many2one(
        comodel_name='library.store',
        string='Tienda',
        required=True,
        ondelete='cascade',
    )
    book_id = fields.Many2one(
        comodel_name='library.book',
        string='Libro',
        required=True,
        ondelete='cascade',
    )
    quantity = fields.Integer(
        string='Cantidad Disponible',
        default=0,
        required=True,
    )
    min_quantity = fields.Integer(
        string='Stock Mínimo de Alerta',
        default=5,
        required=True,
        help='Umbral mínimo antes de requerir reposición a la editorial',
    )
    needs_restock = fields.Boolean(
        string='¿Requiere Reposición?',
        compute='_compute_needs_restock',
        store=True,
    )

    _sql_constraints = [
        ('unique_store_book', 'unique(store_id, book_id)', 'Ya existe una línea de stock para este libro en esta tienda.'),
        ('check_positive_qty', 'CHECK(quantity >= 0)', 'La cantidad de libros no puede ser negativa.'),
        ('check_positive_min', 'CHECK(min_quantity >= 0)', 'El stock mínimo no puede ser negativo.'),
    ]

    @api.depends('quantity', 'min_quantity')
    def _compute_needs_restock(self):
        for line in self:
            line.needs_restock = line.quantity <= line.min_quantity
