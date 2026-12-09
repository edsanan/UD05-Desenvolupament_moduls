# -*- coding: utf-8 -*-
import json
import logging
from psycopg2 import IntegrityError

from odoo import http, Command
from odoo.http import request
from odoo.exceptions import AccessError, UserError, ValidationError

_logger = logging.getLogger(__name__)


class GestiLibroApiController(http.Controller):
    """API RESTful completa (CRUD + acciones de negocio) para GestiLibro en Odoo 18."""

    # =========================================================================
    # MÉTODOS AUXILIARES (Parsing JSON, Serialización y Respuestas Estándar)
    # =========================================================================

    def _parse_json_body(self):
        """Extrae y valida el cuerpo JSON de una petición HTTP (POST/PUT/PATCH)."""
        raw_body = request.httprequest.get_data(as_text=True)
        if not raw_body or not raw_body.strip():
            return {}
        try:
            payload = json.loads(raw_body)
            if not isinstance(payload, dict):
                return None
            return payload
        except (ValueError, TypeError):
            return None

    def _json_ok(self, data, status=200, extra=None):
        """Construye una respuesta JSON estándar de éxito."""
        body = {'status': 'ok', 'data': data}
        if extra:
            body.update(extra)
        return request.make_json_response(body, status=status)

    def _json_error(self, message, status=400, code=None):
        """Construye una respuesta JSON estándar de error con código HTTP real."""
        body = {
            'status': 'error',
            'error': {
                'code': code or status,
                'message': message,
            },
        }
        return request.make_json_response(body, status=status)

    def _serialize_book(self, book, include_details=False):
        """Convierte un registro library.book del ORM en un diccionario serializable a JSON."""
        data = {
            'id': book.id,
            'name': book.name,
            'isbn': book.isbn or None,
            'genre': book.genre,
            'state': book.state,
            'list_price': book.list_price,
            'publication_year': book.publication_year or None,
            'pages': book.pages or None,
            'total_stock': book.total_stock,
            'priority': book.priority,
            'is_favorite': book.is_favorite,
            'publisher': {
                'id': book.publisher_id.id,
                'name': book.publisher_id.name,
            } if book.publisher_id else None,
            'authors': [
                {'id': author.id, 'name': author.name}
                for author in book.author_ids
            ],
        }
        if include_details:
            data.update({
                'description': book.description or '',
                'edition_date': book.edition_date.isoformat() if book.edition_date else None,
                'cost_price': book.cost_price,
                'profit_margin': round(book.profit_margin, 2),
                'profit_margin_percent': round(book.profit_margin_percent * 100.0, 2),
                'stock_by_store': [
                    {
                        'store_id': line.store_id.id,
                        'store_name': line.store_id.name,
                        'quantity': line.quantity,
                        'min_quantity': line.min_quantity,
                        'needs_restock': line.needs_restock,
                    }
                    for line in book.stock_line_ids
                ],
            })
        return data

    def _serialize_order(self, order):
        """Convierte un registro library.order y sus líneas en diccionario JSON."""
        return {
            'id': order.id,
            'name': order.name,
            'state': order.state,
            'date_order': order.date_order.isoformat() if order.date_order else None,
            'amount_total': round(order.amount_total, 2),
            'partner': {
                'id': order.partner_id.id,
                'name': order.partner_id.name,
                'is_library_member': order.partner_id.is_library_member,
            },
            'store': {
                'id': order.store_id.id,
                'name': order.store_id.name,
            },
            'invoice': {
                'id': order.invoice_id.id,
                'name': order.invoice_id.name,
                'state': order.invoice_id.state,
            } if order.invoice_id else None,
            'lines': [
                {
                    'id': line.id,
                    'book_id': line.book_id.id,
                    'book_name': line.book_id.name,
                    'quantity': line.quantity,
                    'price_unit': line.price_unit,
                    'discount': line.discount,
                    'price_subtotal': round(line.price_subtotal, 2),
                }
                for line in order.order_line_ids
            ],
        }

    def _build_book_vals(self, payload, is_create=False):
        """Filtra (whitelist) y prepara los campos permitidos para crear/actualizar un libro."""
        allowed_scalar_fields = (
            'name', 'isbn', 'publication_year', 'edition_date', 'pages',
            'list_price', 'cost_price', 'genre', 'state', 'description',
            'priority', 'is_favorite', 'publisher_id',
        )
        vals = {}
        for field_name in allowed_scalar_fields:
            if field_name in payload:
                vals[field_name] = payload[field_name]

        # Soporte para relación Many2many de autores enviando una lista de IDs: "author_ids": [1, 2]
        if 'author_ids' in payload:
            author_ids = payload['author_ids']
            if not isinstance(author_ids, list) or not all(isinstance(i, int) for i in author_ids):
                raise ValidationError('El campo "author_ids" debe ser una lista de IDs enteros (ej. [1, 2]).')
            vals['author_ids'] = [Command.set(author_ids)]

        if is_create and not vals.get('name'):
            raise ValidationError('El campo "name" (título del libro) es obligatorio.')

        return vals

    # =========================================================================
    # 1. ENDPOINTS PÚBLICOS DE CATÁLOGO (Solo lectura, sin autenticación)
    # =========================================================================

    @http.route(
        '/api/v1/catalog/books',
        type='http',
        auth='public',
        methods=['GET'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def public_list_books(self, **kwargs):
        """GET /api/v1/catalog/books - Catálogo público de libros activos (sin datos internos de coste)."""
        domain = [('active', '=', True)]
        if kwargs.get('genre'):
            domain.append(('genre', '=', kwargs['genre']))
        if kwargs.get('state'):
            domain.append(('state', '=', kwargs['state']))
        if kwargs.get('search'):
            term = kwargs['search']
            domain.extend(['|', ('name', 'ilike', term), ('isbn', 'ilike', term)])

        try:
            if kwargs.get('min_price'):
                domain.append(('list_price', '>=', float(kwargs['min_price'])))
            if kwargs.get('max_price'):
                domain.append(('list_price', '<=', float(kwargs['max_price'])))
            limit = min(max(int(kwargs.get('limit', 20)), 1), 100)
            offset = max(int(kwargs.get('offset', 0)), 0)
        except ValueError:
            return self._json_error(
                'Los parámetros numéricos (limit, offset, min_price, max_price) no son válidos.',
                status=400,
            )

        Book = request.env['library.book'].sudo()
        total = Book.search_count(domain)
        books = Book.search(domain, limit=limit, offset=offset)

        return self._json_ok(
            [self._serialize_book(b, include_details=False) for b in books],
            status=200,
            extra={'meta': {'total': total, 'count': len(books), 'limit': limit, 'offset': offset}},
        )

    # =========================================================================
    # 2. API REST CRUD DE LIBROS (Autenticación nativa Odoo 18: auth='bearer')
    # =========================================================================

    @http.route(
        '/api/v1/books',
        type='http',
        auth='bearer',
        methods=['GET', 'POST'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def books_collection(self, **kwargs):
        """
        GET  /api/v1/books -> Lista libros con filtros y paginación.
        POST /api/v1/books -> Crea un nuevo libro en el catálogo (HTTP 201).
        """
        if request.httprequest.method == 'GET':
            return self._handle_list_books(kwargs)
        return self._handle_create_book()

    @http.route(
        '/api/v1/books/<int:book_id>',
        type='http',
        auth='bearer',
        methods=['GET', 'PUT', 'PATCH', 'DELETE'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def book_resource(self, book_id, **kwargs):
        """
        GET    /api/v1/books/<id> -> Detalle completo de un libro.
        PUT    /api/v1/books/<id> -> Actualiza los datos de un libro.
        PATCH  /api/v1/books/<id> -> Actualización parcial de un libro.
        DELETE /api/v1/books/<id> -> Elimina un libro (sujeto a permisos de usuario).
        """
        method = request.httprequest.method
        if method == 'GET':
            return self._handle_get_book(book_id)
        if method in ('PUT', 'PATCH'):
            return self._handle_update_book(book_id)
        return self._handle_delete_book(book_id)

    def _handle_list_books(self, kwargs):
        try:
            domain = []
            if kwargs.get('genre'):
                domain.append(('genre', '=', kwargs['genre']))
            if kwargs.get('state'):
                domain.append(('state', '=', kwargs['state']))
            if kwargs.get('search'):
                term = kwargs['search']
                domain.extend(['|', ('name', 'ilike', term), ('isbn', 'ilike', term)])

            limit = min(max(int(kwargs.get('limit', 20)), 1), 100)
            offset = max(int(kwargs.get('offset', 0)), 0)

            Book = request.env['library.book']
            total = Book.search_count(domain)
            books = Book.search(domain, limit=limit, offset=offset)

            return self._json_ok(
                [self._serialize_book(b, include_details=False) for b in books],
                status=200,
                extra={'meta': {'total': total, 'count': len(books), 'limit': limit, 'offset': offset}},
            )
        except ValueError:
            return self._json_error('Los parámetros "limit" y "offset" deben ser enteros válidos.', status=400)
        except AccessError as exc:
            return self._json_error(str(exc), status=403)

    def _handle_get_book(self, book_id):
        try:
            book = request.env['library.book'].browse(book_id)
            if not book.exists():
                return self._json_error(f'No existe ningún libro con ID {book_id}.', status=404)
            return self._json_ok(self._serialize_book(book, include_details=True), status=200)
        except AccessError as exc:
            return self._json_error(str(exc), status=403)

    def _handle_create_book(self):
        payload = self._parse_json_body()
        if payload is None:
            return self._json_error('El cuerpo de la petición no contiene un objeto JSON válido.', status=400)

        try:
            vals = self._build_book_vals(payload, is_create=True)
            book = request.env['library.book'].create(vals)
            return self._json_ok(
                self._serialize_book(book, include_details=True),
                status=201,
                extra={'message': f'Libro "{book.name}" creado correctamente.'},
            )
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)
        except IntegrityError as exc:
            request.env.cr.rollback()
            _logger.warning('API REST IntegrityError al crear libro: %s', exc)
            return self._json_error(
                'Conflicto de integridad en base de datos (por ejemplo, ISBN duplicado o precio negativo).',
                status=409,
            )

    def _handle_update_book(self, book_id):
        payload = self._parse_json_body()
        if payload is None:
            return self._json_error('El cuerpo de la petición no contiene un objeto JSON válido.', status=400)

        try:
            book = request.env['library.book'].browse(book_id)
            if not book.exists():
                return self._json_error(f'No existe ningún libro con ID {book_id}.', status=404)

            vals = self._build_book_vals(payload, is_create=False)
            if not vals:
                return self._json_error('No se proporcionó ningún campo actualizable válido.', status=400)

            book.write(vals)
            return self._json_ok(
                self._serialize_book(book, include_details=True),
                status=200,
                extra={'message': f'Libro {book_id} actualizado correctamente.'},
            )
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)
        except IntegrityError as exc:
            request.env.cr.rollback()
            _logger.warning('API REST IntegrityError al actualizar libro %s: %s', book_id, exc)
            return self._json_error(
                'Conflicto de integridad al actualizar el libro (ISBN duplicado o restricción SQL).',
                status=409,
            )

    def _handle_delete_book(self, book_id):
        try:
            book = request.env['library.book'].browse(book_id)
            if not book.exists():
                return self._json_error(f'No existe ningún libro con ID {book_id}.', status=404)

            book_name = book.name
            book.unlink()
            return self._json_ok(
                {'id': book_id, 'deleted': True},
                status=200,
                extra={'message': f'Libro "{book_name}" eliminado correctamente.'},
            )
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(
                f'Permiso denegado: tu usuario no tiene privilegios para eliminar libros. ({exc})',
                status=403,
            )
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except IntegrityError:
            request.env.cr.rollback()
            return self._json_error(
                'No se puede eliminar el libro porque está referenciado en pedidos o registros históricos.',
                status=409,
            )

    # =========================================================================
    # 3. API REST DE PEDIDOS Y AUTORES (One2many y Acciones de Negocio)
    # =========================================================================

    @http.route(
        '/api/v1/orders',
        type='http',
        auth='bearer',
        methods=['GET', 'POST'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def orders_collection(self, **kwargs):
        """
        GET  /api/v1/orders -> Lista pedidos de venta.
        POST /api/v1/orders -> Crea un pedido con múltiples líneas de libros.
        """
        if request.httprequest.method == 'GET':
            try:
                domain = []
                if kwargs.get('state'):
                    domain.append(('state', '=', kwargs['state']))
                if kwargs.get('partner_id'):
                    domain.append(('partner_id', '=', int(kwargs['partner_id'])))

                orders = request.env['library.order'].search(domain, limit=50)
                return self._json_ok([self._serialize_order(o) for o in orders], status=200)
            except ValueError:
                return self._json_error('El parámetro "partner_id" debe ser un entero.', status=400)
            except AccessError as exc:
                return self._json_error(str(exc), status=403)

        payload = self._parse_json_body()
        if payload is None:
            return self._json_error('El cuerpo de la petición no contiene un JSON válido.', status=400)

        partner_id = payload.get('partner_id')
        store_id = payload.get('store_id')
        lines_payload = payload.get('lines', [])

        if not partner_id or not store_id:
            return self._json_error('Los campos "partner_id" y "store_id" son obligatorios.', status=400)
        if not isinstance(lines_payload, list) or not lines_payload:
            return self._json_error('El campo "lines" debe ser una lista con al menos un libro.', status=400)

        try:
            partner = request.env['res.partner'].browse(int(partner_id))
            if not partner.exists():
                return self._json_error(f'No existe el cliente con ID {partner_id}.', status=404)

            store = request.env['library.store'].browse(int(store_id))
            if not store.exists():
                return self._json_error(f'No existe la tienda con ID {store_id}.', status=404)

            order_lines = []
            for item in lines_payload:
                book = request.env['library.book'].browse(int(item.get('book_id', 0)))
                if not book.exists():
                    return self._json_error(f'No existe el libro con ID {item.get("book_id")}.', status=404)
                default_discount = 10.0 if partner.is_library_member else 0.0
                order_lines.append(Command.create({
                    'book_id': book.id,
                    'quantity': int(item.get('quantity', 1)),
                    'price_unit': float(item.get('price_unit', book.list_price)),
                    'discount': float(item.get('discount', default_discount)),
                }))

            order = request.env['library.order'].create({
                'partner_id': partner.id,
                'store_id': store.id,
                'order_line_ids': order_lines,
            })
            return self._json_ok(
                self._serialize_order(order),
                status=201,
                extra={'message': f'Pedido {order.name} creado correctamente.'},
            )
        except (ValueError, TypeError):
            request.env.cr.rollback()
            return self._json_error('Tipos de datos incorrectos en el payload del pedido.', status=400)
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)
        except IntegrityError:
            request.env.cr.rollback()
            return self._json_error('Error de integridad al crear el pedido (verifica cantidades y precios).', status=409)

    @http.route(
        '/api/v1/orders/<int:order_id>/confirm',
        type='http',
        auth='bearer',
        methods=['POST'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def confirm_order(self, order_id, **kwargs):
        """POST /api/v1/orders/<id>/confirm - Ejecuta la lógica de negocio action_confirm()."""
        try:
            order = request.env['library.order'].browse(order_id)
            if not order.exists():
                return self._json_error(f'No existe ningún pedido con ID {order_id}.', status=404)
            order.action_confirm()
            return self._json_ok(
                self._serialize_order(order),
                status=200,
                extra={'message': f'Pedido {order.name} confirmado y stock descontado.'},
            )
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)

    @http.route(
        '/api/v1/orders/<int:order_id>/invoice',
        type='http',
        auth='bearer',
        methods=['POST'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def invoice_order(self, order_id, **kwargs):
        """POST /api/v1/orders/<id>/invoice - Genera la factura en account.move desde la API."""
        try:
            order = request.env['library.order'].browse(order_id)
            if not order.exists():
                return self._json_error(f'No existe ningún pedido con ID {order_id}.', status=404)
            order.action_create_invoice()
            return self._json_ok(
                self._serialize_order(order),
                status=201,
                extra={'message': f'Factura generada correctamente para {order.name}.'},
            )
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)

    @http.route(
        '/api/v1/authors',
        type='http',
        auth='bearer',
        methods=['GET', 'POST'],
        csrf=False,
        cors='*',
        save_session=False,
    )
    def authors_collection(self, **kwargs):
        """GET/POST /api/v1/authors - Listado y alta de autores literarios."""
        if request.httprequest.method == 'GET':
            try:
                authors = request.env['library.author'].search([])
                data = [{
                    'id': a.id,
                    'name': a.name,
                    'nationality': a.nationality or None,
                    'birth_date': a.birth_date.isoformat() if a.birth_date else None,
                    'book_count': a.book_count,
                } for a in authors]
                return self._json_ok(data, status=200)
            except AccessError as exc:
                return self._json_error(str(exc), status=403)

        payload = self._parse_json_body()
        if payload is None or not payload.get('name'):
            return self._json_error('El campo "name" es obligatorio en un JSON válido.', status=400)
        try:
            author = request.env['library.author'].create({
                'name': payload['name'],
                'nationality': payload.get('nationality'),
                'birth_date': payload.get('birth_date'),
                'biography': payload.get('biography'),
            })
            return self._json_ok({'id': author.id, 'name': author.name}, status=201)
        except (ValidationError, UserError) as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=400)
        except AccessError as exc:
            request.env.cr.rollback()
            return self._json_error(str(exc), status=403)
