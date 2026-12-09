# Bloque 6: Creación de APIs REST Completas (CRUD) en Odoo 18

---

## 1. Escenario y Objetivo de Negocio

En el desarrollo empresarial moderno, un ERP rara vez trabaja de forma aislada. Muy a menudo, **Odoo actúa como el *backend* central de datos y lógica de negocio**, mientras que otras aplicaciones externas (una app móvil en Android/Flutter, una web SPA en React/Angular/Vue, un portal de clientes o un programa de escritorio en Java/C#) necesitan **leer, crear, actualizar y eliminar registros** de nuestros módulos.

Para lograr esa interoperabilidad estándar, exponemos una **API RESTful en formato JSON** mediante **Controladores HTTP (`odoo.http.Controller`)**.

En este bloque aprenderás una arquitectura profesional y 100% compatible con **Odoo 18** que podrás reutilizar directamente como base para tus proyectos en otras asignaturas:

- **CRUD completo** sobre libros (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) con códigos de estado HTTP reales (`200`, `201`, `400`, `401`, `403`, `404`, `409`).
- **Autenticación moderna con Claves API (`auth='bearer'`)**, incorporada de forma nativa en Odoo 18, respetando los roles y permisos definidos en `ir.model.access.csv`.
- **Soporte CORS completo (`cors='*'`)** para conectar aplicaciones web frontend sin bloqueos del navegador.
- **Gestión de modelos relacionales (`Many2many`, `One2many`) y ejecución de acciones de negocio** (como crear y confirmar pedidos descontando stock en tienda).

```mermaid
flowchart LR
    C["App Externa (Android / React / Postman / cURL)"] -->|"HTTP + JSON + Bearer Token"| H["Odoo 18 HTTP Controller (@http.route)"]
    H -->|"Valida API Key & Permisos"| ORM["ORM de Odoo (library.book / library.order)"]
    ORM -->|"SQL Seguro"| DB[("PostgreSQL 15")]
    ORM -->|"Serialización JSON + HTTP Status"| C
```

### Mapa de Endpoints de la API de GestiLibro

| Verbo HTTP | Ruta | Autenticación | Operación | Códigos HTTP |
| :---: | :--- | :---: | :--- | :---: |
| `GET` | `/api/v1/catalog/books` | `public` | Catálogo público de libros (con filtros y paginación) | `200`, `400` |
| `GET` | `/api/v1/books` | `bearer` | Listar libros del catálogo con filtros y paginación | `200`, `400`, `401`, `403` |
| `POST` | `/api/v1/books` | `bearer` | Crear un nuevo libro en la base de datos | `201`, `400`, `401`, `403`, `409` |
| `GET` | `/api/v1/books/<id>` | `bearer` | Obtener ficha detallada de un libro y su stock por tienda | `200`, `401`, `403`, `404` |
| `PUT` / `PATCH` | `/api/v1/books/<id>` | `bearer` | Actualizar campos de un libro existente | `200`, `400`, `401`, `403`, `404`, `409` |
| `DELETE` | `/api/v1/books/<id>` | `bearer` | Eliminar un libro (solo si el usuario tiene `perm_unlink`) | `200`, `401`, `403`, `404`, `409` |
| `GET` | `/api/v1/orders` | `bearer` | Listar pedidos de venta con sus líneas y factura | `200`, `400`, `401`, `403` |
| `POST` | `/api/v1/orders` | `bearer` | Crear un pedido de venta con múltiples líneas (`One2many`) | `201`, `400`, `401`, `403`, `404`, `409` |
| `POST` | `/api/v1/orders/<id>/confirm` | `bearer` | Ejecutar la acción de negocio `action_confirm()` (descontar stock) | `200`, `400`, `401`, `403`, `404` |

---

## 2. Mapa de Ficheros del Bloque 6

Los controladores web en Odoo residen por convención dentro de la carpeta `controllers/` y **deben importarse desde el `__init__.py` raíz del módulo**:

```text
code/gestilibro/
├── __init__.py                    # ¡Imprescindible! Añade: from . import controllers
└── controllers/
    ├── __init__.py                # Importa api_controller
    └── api_controller.py          # Clase GestiLibroApiController(http.Controller)
```

---

## 3. Fundamentos de Controladores REST en Odoo 18

Antes de escribir código, conviene dominar las cuatro decisiones arquitectónicas que diferencian una API REST profesional en Odoo 18 de una implementación defectuosa.

### 3.1. Por qué usar `type='http'` y NO `type='json'` para APIs REST

Odoo ofrece dos tipos de rutas en `@http.route(..., type=...)`:

| Característica | `type='json'` (JSON-RPC 2.0 interno de Odoo) | `type='http'` + `request.make_json_response()` (REST Estándar) |
| :--- | :--- | :--- |
| **Verbos HTTP permitidos** | Solo `POST`. No admite `GET`, `PUT`, `PATCH` ni `DELETE`. | Todos: `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`. |
| **Formato de entrada/salida** | Envuelve obligatoriamente todo en `{"jsonrpc": "2.0", "params": {...}}`. | JSON limpio y estándar consumible por cualquier cliente. |
| **Códigos de estado HTTP** | Devuelve **siempre `200 OK`**, incluso cuando hay un error interno. | Códigos HTTP reales: `200`, `201`, `400`, `401`, `403`, `404`, `409`. |
| **Recomendado para** | Comunicación interna del cliente web OWL de Odoo. | **APIs REST consumidas por apps móviles, web SPAs y terceros.** |

!!! info "Regla de oro en Odoo 18"
    Para construir una API REST real que puedan consumir apps externas (Android, Flutter, React, Angular, Postman o cURL), utiliza siempre **`type='http'`** junto con **`request.make_json_response(data, status=...)`** (que serializa automáticamente a JSON con `Content-Type: application/json; charset=utf-8`).

### 3.2. Parámetros Clave del Decorador `@http.route()` en Odoo 18

```python
@http.route(
    '/api/v1/books',
    type='http',
    auth='bearer',
    methods=['GET', 'POST'],
    csrf=False,
    cors='*',
    save_session=False,
)
```

Analicemos cada parámetro:

- **`auth` (Estrategia de Autenticación):**
    - `'public'`: Cualquier usuario (autenticado o anónimo) puede acceder. Ideal para catálogos públicos de solo lectura.
    - `'bearer'` *(Nativo en Odoo 18)*: Exige una cabecera estándar `Authorization: Bearer <CLAVE_API>`. Odoo valida automáticamente la clave contra `res.users.apikeys`, ejecuta la petición **con los permisos exactos de ese usuario** y devuelve `401 Unauthorized` si falta o es inválida.
    - `'user'`: Exige sesión iniciada mediante cookie `session_id` (más orientado a navegadores que a apps móviles).
    - `'none'`: Activo incluso sin base de datos seleccionada (solo para rutas técnicas del servidor).
- **`methods`:** Lista de verbos HTTP aceptados. **Truco vital para CORS:** agrupa todos los verbos de una misma URL en el mismo decorador (`['GET', 'POST']` para la colección y `['GET', 'PUT', 'PATCH', 'DELETE']` para el recurso `/<int:book_id>`). Así, cuando un navegador envíe una petición previa (*preflight*) `OPTIONS`, Odoo 18 responderá automáticamente con `204 No Content` y `Access-Control-Allow-Methods` incluyendo todos esos verbos.
- **`csrf=False`:** Desactiva la validación de token CSRF de formularios HTML. Es **obligatorio** en endpoints REST que reciben `POST`, `PUT`, `PATCH` o `DELETE` desde clientes externos.
- **`cors='*'`:** Permite llamadas desde navegadores alojados en otros dominios/puertos (por ejemplo, un frontend en `http://localhost:5173` o `http://localhost:4200` llamando a Odoo en `http://localhost:8069`). En Odoo 18, al definir `cors='*'`, el framework responde automáticamente a las peticiones `OPTIONS` con `Access-Control-Allow-Headers: Origin, X-Requested-With, Content-Type, Accept, Authorization`. En producción conviene sustituir `'*'` por el dominio exacto del frontend.
- **`save_session=False`:** Buena práctica en APIs REST sin estado (*stateless*): evita que Odoo cree archivos de sesión innecesarios en disco por cada petición automatizada.

!!! warning "Servidores con más de una base de datos"
    Si en tu instancia de PostgreSQL tienes **varias bases de datos de Odoo** a la vez, una petición directa a `http://localhost:8069/api/v1/books` puede devolver `404 Not Found` porque Odoo no sabe a qué base de datos enrutar la llamada.
    
    Para evitarlo en entornos de desarrollo con una BD principal, configura `dbfilter = ^moduls_developer$` en `odoo.conf` (o arranca Odoo con `--db-filter=^moduls_developer$`). En nuestro entorno Docker de GestiLibro solo existe `moduls_developer`, por lo que Odoo la selecciona automáticamente.

---

## 4. Desarrollo Guiado Paso a Paso

---

### Paso 1: Generar una Clave API en Odoo 18 para `auth='bearer'`

Odoo 18 incorpora de serie un gestor de **Claves API** por usuario, lo que elimina la necesidad de programar tablas de tokens JWT a mano o almacenar contraseñas en texto plano en tu app externa.

1. Inicia sesión en Odoo (`http://localhost:8069`) con tu usuario administrador (o con un usuario del grupo *Vendedor* para probar permisos restringidos).
2. Haz clic en tu **avatar** (esquina superior derecha) → **Mi perfil** (o **Preferencias**).
3. Abre la pestaña **Seguridad de la cuenta**.
4. En el apartado **Claves API**, pulsa el botón **Nueva clave de API**.
5. Introduce tu contraseña para confirmar, escribe una descripción (ej. *"App Externa DAM"*), selecciona la duración (ej. *"Persistente"* o *"1 mes"*) y pulsa **Generar clave**.
6. **Copia la clave inmediatamente** (Odoo solo la muestra una vez por seguridad).

![Generación de Clave API en las preferencias de usuario de Odoo 18](assets/images/ud05_21_clave_api_usuario_odoo18.png "Pestaña Seguridad de la cuenta mostrando el asistente de Nueva clave de API")

!!! tip "Captura requerida: `assets/images/ud05_21_clave_api_usuario_odoo18.png`"
    **Qué debe mostrar la imagen:** Pestaña **Seguridad de la cuenta** del perfil de usuario en Odoo 18 con la clave API recién creada listada en la sección *Claves API*.

Para facilitar las pruebas desde la terminal, guarda tu clave en una variable de entorno temporal:

```bash
export ODOO_API_KEY="pega_aqui_tu_clave_api_generada"
```

---

### Paso 2: Estructura del Controlador, Serialización y Seguridad (*Whitelist*)

Primero registramos la carpeta de controladores en el arranque del módulo:

```python title="code/gestilibro/__init__.py"
# -*- coding: utf-8 -*-
from . import models
from . import controllers
```

```python title="code/gestilibro/controllers/__init__.py"
# -*- coding: utf-8 -*-
from . import api_controller
```

Ahora creamos `code/gestilibro/controllers/api_controller.py`. La primera parte de la clase `GestiLibroApiController` define cuatro **métodos auxiliares** que garantizan limpieza, seguridad y un formato JSON uniforme en toda la API:

1. **`_parse_json_body()`:** Lee el cuerpo crudo de la petición (`request.httprequest.get_data(as_text=True)`), lo decodifica con `json.loads` y valida que sea un objeto JSON (`dict`). Si el cliente envía JSON malformado, devuelve `None` para responder `400 Bad Request`.
2. **`_json_ok()` y `_json_error()`:** Envuelven todas las respuestas con una estructura consistente (`{"status": "ok", "data": ...}` o `{"status": "error", "error": {"code": ..., "message": ...}}`) utilizando `request.make_json_response(..., status=...)`.
3. **`_serialize_book()`:** Convierte un registro ORM de `library.book` en un diccionario puro de Python/JSON. Recuerda que los objetos ORM, las fechas (`date`/`datetime`) y los valores vacíos (`False` en campos `Char`) deben transformarse explícitamente (`date.isoformat()`, `or None`, listas de diccionarios para relaciones).
4. **`_build_book_vals()` (*Whitelist* anti *Mass Assignment*):** Nunca pases directamente el diccionario del cliente a `create(payload)` o `write(payload)`. Un atacante podría inyectar campos internos o restringidos. Filtramos únicamente los campos permitidos y convertimos listas de IDs de autores (`"author_ids": [1, 2]`) mediante **`Command.set(author_ids)`**.

```python title="code/gestilibro/controllers/api_controller.py (extracto de helpers)"
import json
import logging
from psycopg2 import IntegrityError

from odoo import http, Command
from odoo.http import request
from odoo.exceptions import AccessError, UserError, ValidationError

_logger = logging.getLogger(__name__)


class GestiLibroApiController(http.Controller):

    def _parse_json_body(self):
        """Extrae y valida el cuerpo JSON de una petición HTTP (POST/PUT/PATCH)."""
        raw_body = request.httprequest.get_data(as_text=True)
        if not raw_body or not raw_body.strip():
            return {}
        try:
            payload = json.loads(raw_body)
            return payload if isinstance(payload, dict) else None
        except (ValueError, TypeError):
            return None

    def _json_ok(self, data, status=200, extra=None):
        body = {'status': 'ok', 'data': data}
        if extra:
            body.update(extra)
        return request.make_json_response(body, status=status)

    def _json_error(self, message, status=400, code=None):
        body = {
            'status': 'error',
            'error': {'code': code or status, 'message': message},
        }
        return request.make_json_response(body, status=status)

    def _build_book_vals(self, payload, is_create=False):
        """Filtra (whitelist) los campos permitidos para evitar mass assignment."""
        allowed_scalar_fields = (
            'name', 'isbn', 'publication_year', 'edition_date', 'pages',
            'list_price', 'cost_price', 'genre', 'state', 'description',
            'priority', 'is_favorite', 'publisher_id',
        )
        vals = {f: payload[f] for f in allowed_scalar_fields if f in payload}

        # Relación Many2many: el cliente envía "author_ids": [1, 2]
        if 'author_ids' in payload:
            author_ids = payload['author_ids']
            if not isinstance(author_ids, list) or not all(isinstance(i, int) for i in author_ids):
                raise ValidationError('El campo "author_ids" debe ser una lista de IDs enteros (ej. [1, 2]).')
            vals['author_ids'] = [Command.set(author_ids)]

        if is_create and not vals.get('name'):
            raise ValidationError('El campo "name" (título del libro) es obligatorio.')

        return vals
```

---

### Paso 3: Endpoints Públicos y CRUD Completo de Libros (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`)

#### 3.1. Catálogo Público de Solo Lectura (`auth='public'`)

Cuando una app externa necesita mostrar un escaparate sin pedir inicio de sesión, exponemos una ruta pública de solo lectura donde **omitimos intencionadamente datos sensibles** (como `cost_price` o márgenes internos):

```python title="code/gestilibro/controllers/api_controller.py (catálogo público)"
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
        domain = [('active', '=', True)]
        if kwargs.get('genre'):
            domain.append(('genre', '=', kwargs['genre']))
        if kwargs.get('state'):
            domain.append(('state', '=', kwargs['state']))
        if kwargs.get('search'):
            term = kwargs['search']
            domain.extend(['|', ('name', 'ilike', term), ('isbn', 'ilike', term)])

        try:
            limit = min(max(int(kwargs.get('limit', 20)), 1), 100)
            offset = max(int(kwargs.get('offset', 0)), 0)
        except ValueError:
            return self._json_error('Los parámetros "limit" y "offset" deben ser números enteros.', status=400)

        Book = request.env['library.book'].sudo()
        total = Book.search_count(domain)
        books = Book.search(domain, limit=limit, offset=offset)

        return self._json_ok(
            [self._serialize_book(b, include_details=False) for b in books],
            status=200,
            extra={'meta': {'total': total, 'count': len(books), 'limit': limit, 'offset': offset}},
        )
```

![Respuesta JSON del catálogo público GET /api/v1/catalog/books](assets/images/ud05_22_get_catalogo_publico_json.png "Consulta GET al endpoint público devolviendo lista de libros y metadatos de paginación")

!!! tip "Captura requerida: `assets/images/ud05_22_get_catalogo_publico_json.png`"
    **Qué debe mostrar la imagen:** Navegador o terminal mostrando la respuesta JSON con HTTP `200 OK` al consultar `http://localhost:8069/api/v1/catalog/books`.

#### 3.2. Rutas Autenticadas CRUD (`auth='bearer'`)

En las rutas protegidas **no utilizamos `.sudo()`**, de manera que Odoo aplica automáticamente los permisos reales del usuario dueño de la Clave API (`ir.model.access.csv`):

```python title="code/gestilibro/controllers/api_controller.py (CRUD de libros)"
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
        method = request.httprequest.method
        if method == 'GET':
            return self._handle_get_book(book_id)
        if method in ('PUT', 'PATCH'):
            return self._handle_update_book(book_id)
        return self._handle_delete_book(book_id)
```

#### 3.3. Gestión Profesional de Excepciones y Transacciones PostgreSQL

Al ejecutar operaciones de escritura (`create`, `write`, `unlink`) dentro de un controlador HTTP, captura siempre las cuatro excepciones clave y **ejecuta `request.env.cr.rollback()` ante cualquier error** para no dejar la transacción PostgreSQL abortada:

- **`(ValidationError, UserError)` → `400 Bad Request`:** Reglas de negocio violadas (ej. ISBN sin 10/13 dígitos o precio de coste superior al PVP).
- **`AccessError` → `403 Forbidden`:** El usuario del token no tiene permisos (ej. un *Vendedor* intentando ejecutar `DELETE /api/v1/books/1`).
- **`not record.exists()` → `404 Not Found`:** El ID solicitado no existe en la tabla.
- **`psycopg2.IntegrityError` → `409 Conflict`:** Violación de una restricción SQL (`UNIQUE` de ISBN duplicado o `CHECK` de precio negativo).

```python title="code/gestilibro/controllers/api_controller.py (ejemplo CREATE con manejo de errores)"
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
        except IntegrityError:
            request.env.cr.rollback()
            return self._json_error(
                'Conflicto de integridad en base de datos (por ejemplo, ISBN duplicado o precio negativo).',
                status=409,
            )
```

---

### ✍️ Tu turno: Ejercicio Guiado 6.1 (Pruebas CRUD Completas con `curl`)

!!! example "Reto interactivo para el alumno"
    Abre una terminal (con tu variable `$ODOO_API_KEY` configurada) y ejecuta el ciclo de vida completo de un libro a través de la API REST:

    1. **Consulta pública (sin token):**
       ```bash
       curl -i "http://localhost:8069/api/v1/catalog/books?limit=5"
       ```
       Comprueba que devuelve `HTTP/1.1 200 OK`, la cabecera `Access-Control-Allow-Origin: *` y la lista de libros en JSON.

    2. **Comprobar seguridad `401 Unauthorized` (sin cabecera `Authorization`):**
       ```bash
       curl -i "http://localhost:8069/api/v1/books"
       ```
       Confirma que Odoo bloquea el acceso devolviendo `HTTP/1.1 401 UNAUTHORIZED`.

    3. **CREATE (`POST` → `201 Created`):**
       ```bash
       curl -i -X POST "http://localhost:8069/api/v1/books" \
         -H "Authorization: Bearer $ODOO_API_KEY" \
         -H "Content-Type: application/json" \
         -d '{
           "name": "Clean Code",
           "isbn": "9780132350884",
           "genre": "technical",
           "list_price": 42.50,
           "cost_price": 20.00,
           "pages": 464
         }'
       ```
       Anota el `id` devuelto (ej. `4`) y comprueba en el navegador de Odoo que el libro ha aparecido al instante en **GestiLibro → Catálogo → Libros**.

    4. **Probar conflicto de ISBN duplicado (`409 Conflict`):** Vuelve a lanzar exactamente el mismo comando `POST` del paso 3. ¿Devuelve `HTTP/1.1 409 CONFLICT` con el mensaje JSON de error?

    5. **READ detalle (`GET`) y UPDATE parcial (`PATCH` → `200 OK`):** *(sustituye `<ID>` por el número obtenido en el paso 3)*:
       ```bash
       curl -i "http://localhost:8069/api/v1/books/<ID>" \
         -H "Authorization: Bearer $ODOO_API_KEY"

       curl -i -X PATCH "http://localhost:8069/api/v1/books/<ID>" \
         -H "Authorization: Bearer $ODOO_API_KEY" \
         -H "Content-Type: application/json" \
         -d '{"list_price": 45.00, "priority": "3"}'
       ```

    6. **DELETE (`DELETE` → `200 OK`) y verificación `404 Not Found`:**
       ```bash
       curl -i -X DELETE "http://localhost:8069/api/v1/books/<ID>" \
         -H "Authorization: Bearer $ODOO_API_KEY"

       curl -i "http://localhost:8069/api/v1/books/<ID>" \
         -H "Authorization: Bearer $ODOO_API_KEY"
       ```
       👉 **Comprobación extra de roles:** Si generas una Clave API para tu usuario *"Vendedor Prueba"* (del Bloque 2) y lanzas el `DELETE`, ¿devuelve Odoo `403 Forbidden` respetando `ir.model.access.csv`?

![Operaciones CRUD completas mediante cURL y Postman](assets/images/ud05_23_post_put_delete_curl_postman.png "Ejecución de POST 201, PATCH 200 y DELETE 200 contra el controlador de GestiLibro")

!!! tip "Captura requerida: `assets/images/ud05_23_post_put_delete_curl_postman.png`"
    **Qué debe mostrar la imagen:** Terminal o Postman mostrando la respuesta `201 Created` tras crear un libro vía `POST /api/v1/books` y su posterior actualización con `PATCH`.

![Gestión de códigos de error HTTP 401, 403 y 409 en la API REST](assets/images/ud05_24_errores_401_403_409_api.png "Respuestas HTTP de error controlado ante falta de token, falta de permisos o ISBN duplicado")

!!! tip "Captura requerida: `assets/images/ud05_24_errores_401_403_409_api.png`"
    **Qué debe mostrar la imagen:** Evidencia de una respuesta `401 Unauthorized` (sin token) y una `409 Conflict` (al intentar duplicar el ISBN).

---

### Paso 4: Modelos Relacionales (`One2many`) y Acciones de Negocio vía REST

En un proyecto real no solo leerás y escribirás tablas planas: también necesitarás **crear registros padre-hijo en una sola petición** (un pedido con sus líneas de libros) y **disparar flujos de estado** del ERP.

En `code/gestilibro/controllers/api_controller.py` implementamos:

1. **`POST /api/v1/orders`:** Recibe `partner_id`, `store_id` y una lista `lines`, construye las líneas hijas mediante **`Command.create({...})`**, aplica automáticamente el 10% de descuento si el cliente es socio y crea todo en una única transacción atómica.
2. **`POST /api/v1/orders/<int:order_id>/confirm`:** Invoca directamente el método de negocio **`order.action_confirm()`**, descontando existencias en la tienda física o devolviendo `400 Bad Request` si no hay stock suficiente.

```python title="code/gestilibro/controllers/api_controller.py (creación y confirmación de pedidos)"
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
```

---

### ✍️ Tu turno: Ejercicio Guiado 6.2 (Crear y Confirmar un Pedido desde la API)

!!! example "Reto interactivo para el alumno"
    1. Consulta el listado de libros (`GET /api/v1/books`) y de pedidos (`GET /api/v1/orders`) para conocer un `partner_id`, un `store_id` (ej. `1`) y un `book_id` que tenga stock disponible en esa tienda.
    2. Crea un nuevo pedido con líneas enviando un JSON compuesto:
       ```bash
       curl -i -X POST "http://localhost:8069/api/v1/orders" \
         -H "Authorization: Bearer $ODOO_API_KEY" \
         -H "Content-Type: application/json" \
         -d '{
           "partner_id": 10,
           "store_id": 1,
           "lines": [
             {"book_id": 1, "quantity": 1}
           ]
         }'
       ```

    3. Confirma el pedido recién creado (sustituyendo `<ORDER_ID>` por el ID devuelto):
       ```bash
       curl -i -X POST "http://localhost:8069/api/v1/orders/<ORDER_ID>/confirm" \
         -H "Authorization: Bearer $ODOO_API_KEY"
       ```

    4. 👉 **Comprobación práctica:** Abre **GestiLibro → Ventas → Pedidos de Venta** en Odoo. ¿Aparece el pedido creado desde la terminal ya en estado **Confirmado** y con el stock descontado en la tienda?

---

### Paso 5: Guía de Consumo desde Aplicaciones Externas (Para tu Proyecto Interdisciplinar)

Cuando desarrolles tu aplicación en otra asignatura (Frontend web con **React/Angular/Vue**, app móvil en **Android/Kotlin** o **Flutter**, o un cliente de escritorio en **Java/Python**), el consumo de tu módulo de Odoo 18 sigue exactamente el estándar REST.

#### 5.1. Ejemplo en JavaScript / TypeScript (`fetch` con `async/await`)

Válido directamente para React, Angular, Vue, Ionic o JavaScript nativo en el navegador (gracias a `cors='*'`):

```javascript
const ODOO_BASE_URL = "http://localhost:8069/api/v1";
const API_KEY = "TU_CLAVE_API_DE_ODOO_18";

const authHeaders = {
  "Authorization": `Bearer ${API_KEY}`,
  "Content-Type": "application/json",
  "Accept": "application/json",
};

// 1. READ: Obtener libros filtrados por género
async function getBooks(genre = "") {
  const query = genre ? `?genre=${encodeURIComponent(genre)}` : "";
  const res = await fetch(`${ODOO_BASE_URL}/books${query}`, {
    method: "GET",
    headers: authHeaders,
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error?.message || "Error al consultar libros");
  return json.data;
}

// 2. CREATE: Crear un nuevo libro
async function createBook(bookPayload) {
  const res = await fetch(`${ODOO_BASE_URL}/books`, {
    method: "POST",
    headers: authHeaders,
    body: JSON.stringify(bookPayload),
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error?.message || "Error al crear libro");
  return json.data; // Devuelve el libro creado con su ID (HTTP 201)
}

// 3. UPDATE: Actualizar precio de un libro
async function updateBookPrice(bookId, newPrice) {
  const res = await fetch(`${ODOO_BASE_URL}/books/${bookId}`, {
    method: "PATCH",
    headers: authHeaders,
    body: JSON.stringify({ list_price: newPrice }),
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error?.message || "Error al actualizar libro");
  return json.data;
}

// 4. DELETE: Eliminar un libro
async function deleteBook(bookId) {
  const res = await fetch(`${ODOO_BASE_URL}/books/${bookId}`, {
    method: "DELETE",
    headers: authHeaders,
  });
  const json = await res.json();
  if (!res.ok) throw new Error(json.error?.message || "Error al eliminar libro");
  return json.data;
}
```

#### 5.2. Configuración en Postman / Insomnia / Thunder Client

Para probar tu API visualmente sin memorizar comandos `curl`:

1. Crea una colección nueva (ej. *GestiLibro API*).
2. En la pestaña **Authorization** de la colección, elige **Type: Bearer Token** y pega tu clave API de Odoo 18.
3. En cada petición `POST` o `PATCH`, selecciona la pestaña **Body → raw → JSON** y escribe el diccionario JSON.
4. En **Android (Retrofit / Volley)** o **Flutter (`http` / `dio`)**, recuerda que desde el emulador de Android tu máquina local no es `localhost`, sino **`http://10.0.2.2:8069/api/v1/...`** (y envía siempre la cabecera `Authorization: Bearer <API_KEY>`).

#### 5.3. Receta Reutilizable en 5 Pasos para Tu Propio Módulo de Odoo 18

Si en tu proyecto de otra asignatura debes exponer un módulo distinto (ej. *clínica*, *gimnasio*, *taller* o *reservas*), sigue siempre esta plantilla:

1. Crea la carpeta `controllers/` con `__init__.py` y `api_controller.py`, e impórtala en el `__init__.py` raíz (`from . import controllers`).
2. Declara dos rutas por entidad con `type='http'`, `auth='bearer'`, `csrf=False`, `cors='*'`, `save_session=False`:
    - `/api/v1/<recurso>` con `methods=['GET', 'POST']`.
    - `/api/v1/<recurso>/<int:record_id>` con `methods=['GET', 'PUT', 'PATCH', 'DELETE']`.
3. Crea un método `_serialize_<recurso>(record)` para convertir los registros ORM a diccionarios JSON limpios (fechas con `.isoformat()`, relaciones como objetos o listas).
4. Valida los campos entrantes con una lista blanca (*whitelist*) y transforma relaciones `Many2many`/`One2many` usando `Command.set(...)` o `Command.create(...)`.
5. Captura siempre `(ValidationError, UserError)` → `400`, `AccessError` → `403`, `not record.exists()` → `404` e `IntegrityError` → `409` ejecutando `request.env.cr.rollback()` antes de retornar `request.make_json_response(..., status=...)`.

---

## 5. Ciclo de Despliegue y Verificación Técnica

Al añadir archivos Python nuevos en `controllers/`, **es obligatorio reiniciar el contenedor de Odoo** para que registre las nuevas rutas HTTP (no es necesario actualizar el esquema XML, aunque `-u library` sigue siendo válido):

```bash
docker restart gestilibro_odoo18
```

Comprobación rápida del soporte **CORS preflight (`OPTIONS`)** desde terminal:

```bash
curl -i -X OPTIONS "http://localhost:8069/api/v1/books"
```

Deberás recibir `HTTP/1.1 204 NO CONTENT` con las cabeceras:

```text
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST
Access-Control-Allow-Headers: Origin, X-Requested-With, Content-Type, Accept, Authorization
```

---

## 6. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`404 Not Found` en todas las rutas `/api/v1/...`** | 1. Falta `from . import controllers` en el `__init__.py` raíz.<br>2. No se reinició Docker tras crear el controlador.<br>3. Existen varias bases de datos en PostgreSQL sin `dbfilter`. | Verifica ambos `__init__.py`, ejecuta `docker restart gestilibro_odoo18` y, si tienes múltiples BDs, configura `--db-filter=^tu_bd$`. |
| **`400 Bad Request: Invalid CSRF token`** | Se omitió `csrf=False` en el decorador `@http.route` de un endpoint `POST`/`PUT`/`PATCH`/`DELETE`. | Añade `csrf=False` en todas las rutas REST consumidas por clientes externos. |
| **El navegador bloquea el `POST` o `DELETE` con error de CORS** | Se definieron `GET` y `POST` en dos funciones separadas sobre la misma URL, provocando que `OPTIONS` solo devuelva `GET` en `Access-Control-Allow-Methods`. | Agrupa todos los verbos de una misma URL en el mismo `@http.route(..., methods=['GET', 'POST'], cors='*')` y despacha con `request.httprequest.method`. |
| **`401 Unauthorized` aunque envié la clave API** | Falta el prefijo `Bearer ` (con espacio) en la cabecera `Authorization`, o la clave expiró/fue revocada. | Envía exactamente `Authorization: Bearer <TU_CLAVE>` y comprueba en Odoo que la clave sigue activa. |
| **`psycopg2.errors.InFailedSqlTransaction`** | Se capturó una excepción `IntegrityError` (ej. ISBN duplicado) sin deshacer la transacción abortada antes de serializar o responder. | Ejecuta siempre `request.env.cr.rollback()` dentro del bloque `except` antes de retornar la respuesta JSON. |
| **`TypeError: Object of type date is not JSON serializable`** | Se intentó incluir un campo `fields.Date` o `fields.Datetime` directamente en un diccionario sin convertirlo (o sin `json_default`). | Usa `record.edition_date.isoformat() if record.edition_date else None` y utiliza siempre `request.make_json_response(...)`. |

---

## 7. Mini-Retos de Ampliación de Fin de Bloque

Afianza todo lo aprendido sobre APIs REST en Odoo 18 resolviendo estos tres desafíos:

1. **API CRUD de Autores (`/api/v1/authors`):** Añade en `controllers/api_controller.py` los endpoints `GET /api/v1/authors` y `POST /api/v1/authors` con `auth='bearer'` y `cors='*'` para que tu app externa pueda listar autores (incluyendo su `book_count`) y dar de alta autores nuevos antes de crear un libro.
2. **Endpoint de Facturación Remota (`POST /api/v1/orders/<int:order_id>/invoice`):** Crea una ruta protegida que invoque `order.action_create_invoice()` (del Bloque 5) y devuelva en JSON el ID, número y estado de la factura generada (`account.move`).
3. **Filtro por Rango de Precios en el Catálogo:** Amplía `GET /api/v1/catalog/books` para admitir los parámetros de consulta opcionales `?min_price=10&max_price=30` añadiendo las tuplas correspondientes al `domain` de búsqueda.

??? success "Solución a los Mini-Retos del Bloque 6"
    1. En `controllers/api_controller.py` (endpoints de Autores):
       ```python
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
           if request.httprequest.method == 'GET':
               authors = request.env['library.author'].search([])
               data = [{
                   'id': a.id,
                   'name': a.name,
                   'nationality': a.nationality or None,
                   'birth_date': a.birth_date.isoformat() if a.birth_date else None,
                   'book_count': a.book_count,
               } for a in authors]
               return self._json_ok(data, status=200)

           payload = self._parse_json_body()
           if not payload or not payload.get('name'):
               return self._json_error('El campo "name" es obligatorio.', status=400)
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
       ```

    2. En `controllers/api_controller.py` (endpoint de facturación remota):
       ```python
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
       ```

    3. En `public_list_books` dentro de `controllers/api_controller.py`:
       ```python
       try:
           if kwargs.get('min_price'):
               domain.append(('list_price', '>=', float(kwargs['min_price'])))
           if kwargs.get('max_price'):
               domain.append(('list_price', '<=', float(kwargs['max_price'])))
       except ValueError:
           return self._json_error('Los parámetros "min_price" y "max_price" deben ser numéricos.', status=400)
       ```

---

## 8. Referencias Oficiales

- [Odoo 18 Developer Reference - Web Controllers (`odoo.http`)](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/http.html)
- [Odoo 18 Developer Reference - External API & API Keys](https://www.odoo.com/documentation/18.0/es/developer/reference/external_api.html)
- [Odoo 18 ORM API Reference - Command API (`odoo.Command`)](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/orm.html#odoo.fields.Command)
- [MDN Web Docs - Códigos de Estado de Respuesta HTTP](https://developer.mozilla.org/es/docs/Web/HTTP/Status)
- [MDN Web Docs - Intercambio de Recursos de Origen Cruzado (CORS)](https://developer.mozilla.org/es/docs/Web/HTTP/CORS)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 6

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_21_clave_api_usuario_odoo18.png` | Pestaña **Seguridad de la cuenta** del perfil de usuario mostrando la clave API generada en Odoo 18. |
| `assets/images/ud05_22_get_catalogo_publico_json.png` | Respuesta JSON `200 OK` al consultar `GET /api/v1/catalog/books` desde el navegador o terminal. |
| `assets/images/ud05_23_post_put_delete_curl_postman.png` | Ejecución en terminal o Postman de las operaciones `POST` (`201 Created`), `PATCH` (`200 OK`) y `DELETE` (`200 OK`). |
| `assets/images/ud05_24_errores_401_403_409_api.png` | Evidencia de códigos de error HTTP controlados (`401` sin token, `403` Vendedor en borrado o `409` ISBN duplicado). |
