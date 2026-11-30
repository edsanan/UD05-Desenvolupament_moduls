# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class LibraryBook(models.Model):
    """Modelo principal para la gestión de libros en el catálogo."""
    _name = 'library.book'
    _description = 'Libro de la Librería'
    _order = 'name'

    name = fields.Char(
        string='Título',
        required=True,
        help='Título completo de la obra o libro',
    )
    isbn = fields.Char(
        string='ISBN',
        size=17,
        help='Identificador internacional normalizado del libro (10 o 13 dígitos con o sin guiones)',
    )
    publication_year = fields.Integer(
        string='Año de Publicación',
        help='Año en el que se publicó esta edición',
    )
    edition_date = fields.Date(
        string='Fecha de Edición',
        help='Fecha concreta en la que se lanzó esta edición',
    )
    pages = fields.Integer(
        string='Número de Páginas',
        help='Extensión total en número de páginas',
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
    profit_margin = fields.Float(
        string='Margen Comercial (€)',
        compute='_compute_profit_margin',
        digits=(10, 2),
        help='Diferencia entre el precio de venta y el precio de coste',
    )
    profit_margin_percent = fields.Float(
        string='% Margen',
        compute='_compute_profit_margin',
        digits=(5, 2),
        help='Porcentaje de rentabilidad sobre el precio de venta',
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
    internal_notes = fields.Html(
        string='Observaciones Internas',
        help='Notas privadas de la librería sobre este ejemplar o tirada',
    )
    cover_image = fields.Binary(
        string='Portada',
        attachment=True,
        help='Imagen de la cubierta del libro',
    )
    active = fields.Boolean(
        string='Activo',
        default=True,
        help='Permite ocultar el registro sin necesidad de eliminarlo de la base de datos',
    )

    # ========================================================
    # RELACIONES ENTRE MODELOS (Many2one, Many2many, One2many)
    # ========================================================
    publisher_id = fields.Many2one(
        comodel_name='library.publisher',
        string='Editorial',
        ondelete='restrict',
        help='Editorial que publica y distribuye el libro',
    )
    author_ids = fields.Many2many(
        comodel_name='library.author',
        relation='library_book_author_rel',
        column1='book_id',
        column2='author_id',
        string='Autores',
        help='Autores o coautores de la obra',
    )
    stock_line_ids = fields.One2many(
        comodel_name='library.store.stock',
        inverse_name='book_id',
        string='Existencias por Tienda',
    )
    total_stock = fields.Integer(
        string='Stock Total Disponible',
        compute='_compute_total_stock',
        store=True,
        help='Suma acumulada de ejemplares disponibles en todas las tiendas',
    )

    # ========================================================
    # RESTRICCIONES SQL (_sql_constraints)
    # ========================================================
    _sql_constraints = [
        ('unique_isbn', 'unique(isbn)', 'Ya existe otro libro registrado con este número ISBN.'),
        ('check_positive_list_price', 'CHECK(list_price >= 0)', 'El precio de venta debe ser mayor o igual a 0.'),
        ('check_positive_cost_price', 'CHECK(cost_price >= 0)', 'El precio de coste debe ser mayor o igual a 0.'),
    ]

    # ========================================================
    # MÉTODOS COMPUTADOS (@api.depends)
    # ========================================================
    @api.depends('stock_line_ids.quantity')
    def _compute_total_stock(self):
        for book in self:
            book.total_stock = sum(line.quantity for line in book.stock_line_ids)

    @api.depends('list_price', 'cost_price')
    def _compute_profit_margin(self):
        for book in self:
            margin = book.list_price - book.cost_price
            book.profit_margin = margin
            if book.list_price > 0:
                book.profit_margin_percent = (margin / book.list_price) * 100.0
            else:
                book.profit_margin_percent = 0.0

    # ========================================================
    # VALIDACIONES PYTHON (@api.constrains)
    # ========================================================
    @api.constrains('isbn')
    def _check_isbn(self):
        for book in self:
            if book.isbn:
                # Limpiar guiones y espacios
                clean_isbn = re.sub(r'[-\s]', '', book.isbn)
                if len(clean_isbn) not in (10, 13) or not clean_isbn.isdigit():
                    raise ValidationError(
                        f'El ISBN "{book.isbn}" no es válido. Debe contener exactamente 10 o 13 dígitos numéricos.'
                    )

    @api.constrains('cost_price', 'list_price')
    def _check_prices(self):
        for book in self:
            if book.cost_price > book.list_price and book.list_price > 0:
                raise ValidationError(
                    f'El precio de coste ({book.cost_price:.2f} €) no puede ser superior al precio de venta ({book.list_price:.2f} €).'
                )

    # ========================================================
    # BOTONES DE ACCIÓN (Lógica de Negocio)
    # ========================================================
    def action_set_sold_out(self):
        """Cambia el estado del libro a Agotado."""
        for book in self:
            book.state = 'sold_out'

    def action_set_available(self):
        """Cambia el estado del libro a Disponible."""
        for book in self:
            book.state = 'available'
