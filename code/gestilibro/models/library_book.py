# -*- coding: utf-8 -*-
from odoo import models, fields


class LibraryBook(models.Model):
    """Modelo principal para la gestión de libros en el catálogo."""
    _name = 'library.book'
    _description = 'Libro de la Librería'

    name = fields.Char(
        string='Título',
        required=True,
        help='Título completo de la obra o libro',
    )
    isbn = fields.Char(
        string='ISBN',
        size=13,
        help='Identificador internacional normalizado del libro (13 dígitos)',
    )
    publication_year = fields.Integer(
        string='Año de Publicación',
        help='Año en el que se publicó esta edición',
    )
    list_price = fields.Float(
        string='Precio de Venta',
        digits=(10, 2),
        default=0.0,
        help='Precio de venta al público en euros (€)',
    )
    cost_price = fields.Float(
        string='Precio de Coste',
        digits=(10, 2),
        default=0.0,
        help='Coste de adquisición del libro a la editorial o distribuidor',
    )
    genre = fields.Selection(
        selection=[
            ('fiction', 'Ficción'),
            ('non_fiction', 'No Ficción'),
            ('children', 'Infantil y Juvenil'),
            ('comic', 'Cómic y Manga'),
            ('technical', 'Técnico y Universitario'),
            ('other', 'Otros'),
        ],
        string='Género Literario',
        default='fiction',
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
    )
    description = fields.Text(
        string='Sinopsis',
        help='Resumen argumental o descripción del contenido del libro',
    )
    cover_image = fields.Binary(
        string='Portada',
        attachment=True,
        help='Imagen de la cubierta del libro',
    )
    pages = fields.Integer(
        string='Número de Páginas',
        help='Extensión total en número de páginas',
    )
    edition_date = fields.Date(
        string='Fecha de Edición',
        help='Fecha concreta en la que se lanzó esta edición',
    )
    internal_notes = fields.Html(
        string='Observaciones Internas',
        help='Notas privadas de la librería sobre este ejemplar o tirada',
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
        help='Permite ocultar el registro sin necesidad de eliminarlo de la base de datos',
    )
