# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class LibraryAuthor(models.Model):
    """Modelo para la gestión de autores literarios."""
    _name = 'library.author'
    _description = 'Autor Literario'
    _order = 'name'

    name = fields.Char(
        string='Nombre Completo',
        required=True,
        help='Nombre y apellidos del autor',
    )
    nationality = fields.Char(
        string='Nacionalidad',
        help='País de origen o nacionalidad del autor',
    )
    birth_date = fields.Date(
        string='Fecha de Nacimiento',
    )
    biography = fields.Text(
        string='Biografía',
        help='Breve reseña biográfica de la trayectoria del autor',
    )
    book_ids = fields.Many2many(
        comodel_name='library.book',
        relation='library_book_author_rel',
        column1='author_id',
        column2='book_id',
        string='Libros Publicados',
    )
    book_count = fields.Integer(
        string='Número de Libros',
        compute='_compute_book_count',
        store=True,
    )

    @api.depends('book_ids')
    def _compute_book_count(self):
        for author in self:
            author.book_count = len(author.book_ids)

    @api.constrains('birth_date')
    def _check_birth_date(self):
        for author in self:
            if author.birth_date and author.birth_date > date.today():
                raise ValidationError('La fecha de nacimiento no puede ser posterior a la fecha actual.')

    def action_view_books(self):
        """Abre el catálogo de libros filtrado por las obras de este autor."""
        self.ensure_one()
        return {
            'name': f'Libros de {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'library.book',
            'view_mode': 'kanban,list,form',
            'domain': [('id', 'in', self.book_ids.ids)],
            'context': {'default_author_ids': [(4, self.id)]},
        }
