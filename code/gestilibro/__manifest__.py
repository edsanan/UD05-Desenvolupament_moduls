# -*- coding: utf-8 -*-
{
    'name': 'GestiLibro',
    'version': '18.0.1.0.0',
    'category': 'Sales/Library',
    'summary': 'Gestión integral de cadena de librerías, catálogo y ventas',
    'description': """
GestiLibro: Módulo de Gestión de Librerías
==========================================
Módulo desarrollado para el aprendizaje del framework de Odoo 18.0 en el módulo
profesional de Sistemas de Gestión Empresarial (2º DAM).

Funcionalidades del módulo:
---------------------------
* Catálogo de libros con precios, géneros, portadas y sinopsis.
* Gestión de autores, editoriales y tiendas físicas.
* Control de stock distribuido por tienda.
* Gestión de pedidos de venta y clientes.
* Facturación automatizada mediante integración con account.move.
* API REST para integración con aplicaciones externas (web / móvil).
    """,
    'author': 'Profesorado SGE - 2º DAM',
    'website': 'https://github.com/eduard/gestilibro',
    'license': 'LGPL-3',
    'application': True,
    'installable': True,
    'depends': [
        'base',
        'mail',
        'account',
    ],
    'data': [
        # Seguridad: grupos primero, accesos después
        'security/res_groups.xml',
        'security/ir.model.access.csv',
        # Datos iniciales (secuencias)
        'data/library_sequence_data.xml',
        # Vistas: vistas y acciones primero, menús al final
        'views/library_book_views.xml',
        'views/library_author_views.xml',
        'views/library_publisher_views.xml',
        'views/library_store_views.xml',
        'views/library_order_views.xml',
        'views/res_partner_views.xml',
        'views/library_menus.xml',
    ],
    'demo': [],
}
