# -*- coding: utf-8 -*-
from odoo import models, fields, api


class LibraryPublisher(models.Model):
    """Modelo para la gestión de editoriales."""
    _name = 'library.publisher'
    _description = 'Editorial'
    _order = 'name'

    name = fields.Char(
        string='Nombre Editorial',
        required=True,
        help='Razón social o nombre comercial de la editorial',
    )
    country_id = fields.Many2one(
        comodel_name='res.country',
        string='País',
        help='País de la sede principal de la editorial',
    )
    website = fields.Char(
        string='Sitio Web',
        help='Dirección web oficial de la editorial',
    )
    phone = fields.Char(
        string='Teléfono de Contacto',
    )
    book_ids = fields.One2many(
        comodel_name='library.book',
        inverse_name='publisher_id',
        string='Catálogo de Libros',
    )
    book_count = fields.Integer(
        string='Títulos Publicados',
        compute='_compute_book_count',
        store=True,
    )

    _sql_constraints = [
        ('unique_publisher_name', 'unique(name)', 'Ya existe una editorial registrada con este nombre.'),
    ]

    @api.depends('book_ids')
    def _compute_book_count(self):
        for publisher in self:
            publisher.book_count = len(publisher.book_ids)
