# Unidad Didáctica 05: Desarrollo de Módulos en Odoo 18

Bienvenido a la **Unidad Didáctica 05: Desarrollo de Módulos en Odoo 18** del módulo profesional de *Sistemas de Gestión Empresarial* (SGE) para el ciclo de **Desarrollo de Aplicaciones Multiplataforma (DAM)**.

El objetivo central de esta unidad es aprender a extender, personalizar y crear desde cero soluciones empresariales sobre el framework de **Odoo 18.0 Community**, utilizando como caso de estudio un proyecto integrador y tangible: **GestiLibro**.

---

## El Caso de Negocio: GestiLibro

**GestiLibro** es un módulo de gestión diseñado para una cadena de librerías independiente. La empresa gestiona un catálogo editorial físico, almacena libros en distintas tiendas, trabaja con autores y editoriales, y necesita controlar las ventas a sus clientes e integrarse con la facturación y aplicaciones externas.

```mermaid
erDiagram
    LIBRARY_BOOK ||--o{ LIBRARY_ORDER_LINE : "se vende en"
    LIBRARY_BOOK }|--|{ RES_PARTNER : "autores"
    LIBRARY_BOOK }|--|| RES_PARTNER : "editorial"
    LIBRARY_BOOK ||--o{ LIBRARY_STORE_STOCK : "stock en tienda"
    LIBRARY_STORE ||--o{ LIBRARY_STORE_STOCK : "almacena"
    LIBRARY_ORDER ||--|{ LIBRARY_ORDER_LINE : "contiene"
    LIBRARY_ORDER }|--|| RES_PARTNER : "cliente"
    LIBRARY_ORDER ||--o| ACCOUNT_MOVE : "genera factura"
```

A lo largo de los diferentes bloques didácticos construiremos este módulo paso a paso, asegurando que cada concepto teórico se aplique de forma directa sobre código real y funcional.

---

## Estructura de la Unidad

Los contenidos se articulan en **6 bloques didácticos** que cubren de principio a fin el ciclo de vida del desarrollo en Odoo 18:

| Bloque | Título | Capítulos Odoo 18 | Contenidos Principales |
| :---: | :--- | :---: | :--- |
| **01** | [**Arquitectura y Modelo Base**](01_arquitectura_base.md) | Cap. 1, 2 y 3 | Arquitectura multitier, estructura del addon (`__manifest__.py`), modelos ORM y tipos de campos básicos. |
| **02** | [**Seguridad y Primeras Vistas UI**](02_seguridad_vistas.md) | Cap. 4, 5 y 6 | Grupos (`res.groups`), permisos CSV, acciones de ventana, menús y vistas nativas Odoo 18 (`<list>`, `<form>`, `<search>`). |
| **03** | [**Relaciones ORM y Lógica de Negocio**](03_relaciones_logica.md) | Cap. 7, 8, 9 y 10 | Relaciones (`Many2one`, `One2many`, `Many2many`), campos `@api.depends`, disparadores `@api.onchange`, botones y restricciones. |
| **04** | [**Experiencia de Usuario y Kanban**](04_ux_kanban.md) | Cap. 11 y 14 | Widgets modernos de Odoo 18, ordenación (`_order`), stat buttons, plantillas QWeb y diseño de tarjetas Kanban. |
| **05** | [**Herencia y Facturación**](05_herencia_facturacion.md) | Cap. 12, 13 y 15 | Herencia de modelos y vistas (`<xpath>`), integración contable con `account.move` y buenas prácticas. |
| **06** | [**API REST con Controladores**](06_api_rest.md) | Ampliación | Exposición de servicios web externos mediante controladores HTTP/JSON (`@http.route`) para aplicaciones móviles/web. |

---

## Entorno de Trabajo y Requisitos

Para seguir estas prácticas de manera óptima utilizaremos el entorno Docker configurado con:

- **Odoo 18.0 Community** ejecutándose sobre Python 3.12.
- **PostgreSQL 15** como motor de base de datos relacional.
- Directorio de addons locales montado en `/mnt/extra-addons`.
- Modo desarrollador activado en la interfaz web (`?debug=1`).
