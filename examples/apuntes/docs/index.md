# Sistemas de Gestión Empresarial (SGE)

Bienvenido a la guía técnica y práctica del módulo **Sistemas de Gestión Empresarial** para el ciclo de **Desarrollo de Aplicaciones Multiplataforma (2º DAM)**.

El objetivo de esta documentación es guiarte en la configuración, parametrización operativa y extensión de **Odoo 18.0** en un entorno contenerizado con Docker Compose.

---

## Estructura de Contenidos

1. [Instalación de módulos no oficiales: OCA](01_modulos_oca.md)
    - Entorno comunitario de Odoo y repositorio OCA.
    - Arquitectura de carpetas y directiva `addons_path`.
    - Integración en Docker Compose y control de permisos en Linux.
    - Modos de instalación y dependencias externas en Python.

2. [Inventario y Gestión de Stock](02_inventario.md)
    - Configuración de almacenes, ubicaciones internas y virtuales.
    - Tipos de productos (almacenable, consumible, servicio) y métodos de coste.
    - Albaranes, recepciones, entregas y transferencias internas.
    - Trazabilidad: lotes, números de serie y reglas de inventario.

3. [Compras y Tarifas de Proveedor](03_compras.md)
    - Solicitudes de presupuesto (RfQ) y pedidos de compra confirmados.
    - Flujo de recepción de mercancía y facturación de compra.
    - Listas de precios y condiciones comerciales por proveedor.

4. [Ventas y Ciclo Comercial](04_ventas_ciclo.md)
    - Presupuestos, confirmación de pedidos de venta y reserva de stock.
    - Expedición y albaranes de entrega.
    - Facturación a clientes y políticas de facturación (entregado vs. pedido).

5. [Tarifas y Listas de Precios de Venta](05_ventas_tarifas.md)
    - Estrategias de precios fijas, fórmulas y descuentos porcentuales.
    - Segmentación por cliente, divisa, cantidad mínima y fecha.
    - Márgenes comerciales sobre coste y reglas de redondeo.

---

## Requisitos Previos del Entorno

- Docker Engine y Docker Compose instalados en el sistema anfitrión.
- Instancia local de Odoo 18.0 enlazada a PostgreSQL 15 (`http://localhost:8069`).
- Acceso a terminal bash y permisos de superusuario (`sudo`).
