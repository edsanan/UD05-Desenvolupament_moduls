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
