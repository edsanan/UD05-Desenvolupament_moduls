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
    ],
    'data': [
        # La seguridad y las vistas se incorporarán en el Bloque 2
    ],
    'demo': [],
}
