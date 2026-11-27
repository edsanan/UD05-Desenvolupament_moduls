# Bloque 1: Arquitectura y Modelo Base (GestiLibro)

---

## 1. Escenario y Objetivo de Negocio

En cualquier empresa comercial, el catálogo de productos es el corazón operativo sobre el que giran las ventas, las compras, el inventario y la facturación. 

En nuestro caso de estudio, **GestiLibro**, gestionamos una cadena de librerías independiente. Una librería no vende artículos genéricos: comercializa libros, los cuales poseen características muy particulares que un sistema ERP estándar no modela de forma nativa con suficiente detalle:

* Disponen de un identificador universal estandarizado (**ISBN** de 13 dígitos).
* Requieren información bibliográfica (**título, año de edición, género literario, sinopsis**).
* Cuentan con soporte multimedia (la **portada física** del ejemplar).
* Tienen doble valoración económica (**precio de coste** frente a **precio de venta al público**).
* Tienen un ciclo de disponibilidad comercial (**disponible, agotado o descatalogado**).

El objetivo de este primer bloque es construir los cimientos de la aplicación: comprender la arquitectura interna de Odoo 18, estructurar un módulo profesional desde cero y definir nuestro primer modelo de datos relacional mediante el **ORM (Object-Relational Mapping)** de Odoo.

```mermaid
flowchart LR
    A["Cliente Web (Navegador)"] <-->|"HTTP / JSON-RPC"| B["Servidor Odoo 18 (Python ORM)"]
    B <-->|"SQL (psycopg2)"| C[("Base de Datos PostgreSQL 15")]
    subgraph Modulo ["Módulo GestiLibro (Addon)"]
        D["__manifest__.py (Metadatos)"]
        E["models/library_book.py (Modelo ORM)"]
    end
    B --- Modulo
```

---

## 2. Arquitectura de Odoo 18 y Mapa de Ficheros

Odoo se basa en una arquitectura **multicapa (*multitier*)**:

1. **Capa de Presentación:** Interfaz web cliente desarrollada en JavaScript (basada en el framework reactivo **OWL - Odoo Web Library**), HTML5 y CSS/SCSS.
2. **Capa de Lógica de Negocio y Aplicación:** El servidor central de Odoo escrito en **Python 3.12**. Aquí reside el **ORM**, los controladores y el motor de flujos.
3. **Capa de Persistencia de Datos:** El gestor de bases de datos relacionales **PostgreSQL 15**. El desarrollador de Odoo prácticamente nunca escribe sentencias SQL directas (`CREATE TABLE`, `INSERT`, `UPDATE`); el ORM traduce automáticamente las clases y campos de Python a tablas y columnas en la base de datos.

### 2.1. Anatomía de un Addon en Odoo 18

En Odoo, cualquier funcionalidad o personalización se empaqueta como un **Addon** (o módulo). Un módulo es simplemente un paquete estándar de Python que contiene un archivo de metadatos especial denominado `__manifest__.py`.

Para este primer bloque, la estructura del módulo `library` (enlazado como `code/gestilibro`) es la siguiente:

```text
code/gestilibro/
├── __init__.py               # Punto de entrada Python: importa el paquete models
├── __manifest__.py           # Declaración y metadatos del módulo para Odoo
└── models/
    ├── __init__.py           # Importa cada modelo definido en la carpeta
    └── library_book.py       # Definición de la clase ORM library.book y sus campos
```

---

## 3. Desarrollo Guiado Paso a Paso

A continuación, crearemos e implementaremos cada archivo del módulo explicando su funcionamiento interno y las novedades aplicables a **Odoo 18.0**.

### Paso 1: El Manifiesto del Módulo (`__manifest__.py`)

El manifiesto es un diccionario de Python que describe qué es el módulo, qué requisitos tiene y qué recursos (vistas, datos, reglas de seguridad) debe cargar Odoo al instalarlo.

```python title="code/gestilibro/__manifest__.py"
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
        # Las reglas de seguridad y las vistas XML se añadirán en los siguientes bloques
    ],
    'demo': [],
}
```

#### Elementos clave del Manifiesto:
- `'name'`: Nombre comercial y descriptivo que se muestra en el menú de Aplicaciones.
- `'version'`: Sigue la convención `<versión_odoo>.<major>.<minor>.<patch>`. Al estar en Odoo 18, comienza estrictamente por `18.0.1.0.0`.
- `'application': True`: Indica a Odoo que este módulo es una **Aplicación principal** con entidad de negocio propia, lo que permite que aparezca en el filtro principal de *"Aplicaciones"* del panel de administración en lugar de considerarse un módulo técnico secundario.
- `'installable': True`: Permite que Odoo instale el módulo en la base de datos.
- `'depends': ['base']`: Lista los módulos requeridos para que este addon funcione. El módulo `base` es el núcleo obligatorio de Odoo (contiene los modelos maestros de usuarios, compañías y socios).
- `'data'`: Lista ordenada de ficheros XML y CSV que Odoo leerá e insertará en la base de datos durante la instalación o actualización.

---

### Paso 2: El Sistema de Importaciones Python (`__init__.py`)

Para que el intérprete de Python y el cargador de módulos de Odoo reconozcan nuestras clases, es obligatorio que cada directorio contenga un archivo `__init__.py`.

1. En la raíz del módulo:
```python title="code/gestilibro/__init__.py"
# -*- coding: utf-8 -*-
from . import models
```

2. Dentro de la carpeta `models/`:
```python title="code/gestilibro/models/__init__.py"
# -*- coding: utf-8 -*-
from . import library_book
```

!!! note "Regla de Oro en Odoo"
    Cada vez que crees un nuevo fichero `.py` con un modelo, **debes importarlo** en el `__init__.py` de su carpeta correspondiente. Si lo olvidas, Python no ejecutará el archivo y Odoo ignorará el modelo por completo sin emitir ningún aviso de error.

---

### Paso 3: El Modelo ORM (`library_book.py`)

Un modelo en Odoo es una clase de Python que hereda de `models.Model`. Al heredar de esta clase, el ORM de Odoo se encarga de crear una tabla en PostgreSQL con el nombre del modelo (sustituyendo los puntos `.` por guiones bajos `_`).

Creamos el archivo `library_book.py` con el modelo `library.book`:

```python title="code/gestilibro/models/library_book.py"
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
    active = fields.Boolean(
        string='Activo',
        default=True,
        help='Permite ocultar el registro sin necesidad de eliminarlo de la base de datos',
    )
```

---

### Paso 4: Análisis Detallado de los Componentes del Modelo

#### 1. Atributos Especiales de Clase
- **`_name = 'library.book'`**: Define el identificador único del modelo dentro del entorno Odoo. El ORM creará automáticamente la tabla `library_book` en la base de datos PostgreSQL.
- **`_description = 'Libro de la Librería'`**: Nombre legible del modelo para el usuario y el sistema de auditoría. Es un atributo obligatorio en Odoo para evitar advertencias en los registros (*logs*).

#### 2. Tipos de Campos Básicos Utilizados
- **`fields.Char`**: Cadena de texto corta en una sola línea (VARCHAR en SQL). Con el atributo `size=13` limitamos la longitud máxima del ISBN.
- **`fields.Integer`**: Número entero (INTEGER en SQL). Útil para cantidades sin decimales o años.
- **`fields.Float`**: Número de punto flotante con soporte para precisión decimal configurable mediante `digits=(10, 2)` (10 dígitos en total, 2 de ellos decimales).
- **`fields.Selection`**: Desplegable de opciones predefinidas. Se define mediante una lista de tuplas con el formato `[('clave_bd', 'Etiqueta Visible')]`. En la base de datos PostgreSQL se almacena únicamente la clave como VARCHAR, mientras que la interfaz web muestra la etiqueta traducible.
- **`fields.Text`**: Texto largo multilínea sin límite de caracteres (TEXT en SQL). Ideal para la sinopsis o descripción argumental.
- **`fields.Binary`**: Almacenamiento de archivos binarios (imágenes, documentos PDF). Al especificar `attachment=True`, Odoo no almacena los bytes pesados dentro de la tabla de PostgreSQL, sino en el **filestore** del sistema de archivos (`/var/lib/odoo/filestore`), optimizando el rendimiento de la base de datos.
- **`fields.Boolean`**: Campo booleano de verdadero o falso (BOOLEAN en SQL).

#### 3. Campos Automáticos y Reservados del ORM
Cada vez que Odoo crea una tabla a partir de un modelo, inyecta automáticamente varios campos de auditoría sin que tengamos que declararlos:

| Campo | Tipo | Función |
| :--- | :--- | :--- |
| `id` | `Integer` | Clave primaria autonumérica única (`SERIAL PRIMARY KEY`). |
| `create_date` | `Datetime` | Fecha y hora exacta de creación del registro. |
| `create_uid` | `Many2one (res.users)` | Usuario que creó el registro. |
| `write_date` | `Datetime` | Fecha y hora de la última modificación. |
| `write_uid` | `Many2one (res.users)` | Usuario que realizó la última modificación. |
| `active` | `Boolean` | Campo reservado para el borrado lógico (*soft delete*). Si un registro tiene `active=False`, se vuelve invisible en las búsquedas y vistas por defecto. |

---

## 4. Ciclo de Despliegue y Verificación

Para comprobar que nuestro módulo es reconocido por Odoo y que el ORM crea la tabla correspondiente en PostgreSQL, seguiremos los siguientes pasos:

### 4.1. Arrancar el Entorno Docker

Nos situamos en el directorio del proyecto y levantamos los contenedores:

```bash
cd ~/projectes/26-27/gestiLibro
docker compose up -d
```

Podemos consultar los registros (*logs*) en tiempo real del contenedor para comprobar que Odoo ha arrancado sin errores:

```bash
docker logs -f gestilibro_odoo18
```

### 4.2. Actualizar la Lista de Aplicaciones

1. Abre tu navegador web y accede a `http://localhost:8069`.
2. Inicia sesión con las credenciales de administrador de tu base de datos de pruebas.
3. Activa el **Modo Desarrollador** accediendo a **Ajustes** y pulsando en **Activar modo de desarrollador** (o añadiendo `?debug=1` en la URL tras `web`).
4. Ve al menú **Aplicaciones**.
5. En la barra superior, haz clic en **Actualizar lista de aplicaciones** y pulsa el botón **Actualizar** en la ventana emergente.

![Actualizar lista de aplicaciones en Odoo 18](assets/images/ud05_01_actualizar_lista_apps.png "Ventana modal para actualizar el listado de aplicaciones de Odoo")

> [!TIP] Captura requerida: `assets/images/ud05_01_actualizar_lista_apps.png`
> **Qué debe mostrar la imagen:** Menú de Aplicaciones en Odoo 18 con el botón "Actualizar lista de aplicaciones" abierto y la confirmación en pantalla.

### 4.3. Instalar el Módulo GestiLibro

1. En el buscador del panel de Aplicaciones, elimina el filtro por defecto *"Aplicaciones"* si no aparece y busca `GestiLibro`.
2. Haz clic en el botón **Activar / Instalar**.

![Módulo GestiLibro en el catálogo de aplicaciones](assets/images/ud05_02_modulo_gestilibro_apps.png "Tarjeta del módulo GestiLibro lista para instalar")

> [!TIP] Captura requerida: `assets/images/ud05_02_modulo_gestilibro_apps.png`
> **Qué debe mostrar la imagen:** La tarjeta del módulo "GestiLibro" con su descripción y el botón "Activar" visible.

### 4.4. Comprobación del Modelo en la Base de Datos

Podemos verificar que el ORM ha cumplido su trabajo consultando directamente la base de datos PostgreSQL desde el contenedor:

```bash
docker exec -it gestilibro_db psql -U odoo -d postgres -c "\d library_book"
```

El resultado mostrará la tabla creada automáticamente con todas las columnas correspondientes a nuestros campos Python:

```text
                                         Tabla «public.library_book»
      Columna      |            Tipo             |                        Modificadores                        
-------------------+-----------------------------+-------------------------------------------------------------
 id                | integer                     | not null default nextval('library_book_id_seq'::regclass)
 name              | character varying           | not null
 isbn              | character varying(13)       | 
 publication_year  | integer                     | 
 list_price        | double precision            | 
 cost_price        | double precision            | 
 genre             | character varying           | 
 state             | character varying           | not null
 description       | text                        | 
 active            | boolean                     | 
 create_uid        | integer                     | 
 create_date       | timestamp without time zone | 
 write_uid         | integer                     | 
 write_date        | timestamp without time zone | 
```

También podemos comprobarlo desde la interfaz gráfica de Odoo en modo desarrollador accediendo a:  
**Ajustes** → **Técnico** → **Estructura de la base de datos** → **Modelos** y buscando `library.book`.

![Inspección del modelo library.book en el menú Técnico](assets/images/ud05_03_inspeccion_modelo_debug.png "Detalle del modelo library.book y sus campos en Odoo")

> [!TIP] Captura requerida: `assets/images/ud05_03_inspeccion_modelo_debug.png`
> **Qué debe mostrar la imagen:** Vista formulario del modelo `library.book` dentro de Ajustes > Técnico > Modelos, listando todos los campos creados.

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

Al comenzar con el desarrollo de módulos en Odoo, es muy habitual encontrarse con ciertas incidencias comunes:

| Error / Síntoma | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **El módulo no aparece en la lista de Aplicaciones** | 1. La carpeta no está mapeada en `addons_path` (`/mnt/extra-addons`).<br>2. Error de sintaxis en `__manifest__.py`.<br>3. No se ha pulsado *"Actualizar lista de aplicaciones"*. | Revisa el archivo `docker-compose.yml`, valida que el manifiesto no tenga comas sobrantes o faltantes con `python3 -m py_compile __manifest__.py` y actualiza la lista. |
| **El modelo no crea la tabla en PostgreSQL** | El archivo del modelo no ha sido importado en `models/__init__.py`, o la carpeta `models` no está en el `__init__.py` raíz. | Asegúrate de incluir `from . import library_book` en `models/__init__.py`. |
| **Los cambios en el código Python no tienen efecto** | Python compila los archivos `.py` en memoria durante el arranque del proceso de Odoo. | Es **imprescindible reiniciar el servicio web** tras cualquier modificación en código Python (`docker restart gestilibro_odoo18`). *(En XML no siempre es necesario si se usa `--dev=xml`, pero en Python sí)*. |
| **`Permission Denied` al leer archivos del módulo** | Los permisos locales de Linux impiden que el usuario del contenedor Docker acceda al directorio. | Ejecuta `chmod -R 777 ~/projectes/26-27/gestiLibro/volumesOdoo` en tu máquina anfitriona. |

---

## 6. Mini-Reto Práctico: Ampliación del Modelo

Para consolidar los conceptos de este bloque antes de pasar a la seguridad y las vistas, realiza las siguientes ampliaciones sobre `library.book`:

1. **Número de Páginas:** Añade un campo entero llamado `pages` con la etiqueta *"Número de Páginas"*.
2. **Fecha de Edición:** Añade un campo de tipo fecha denominado `edition_date` (`fields.Date`) con la etiqueta *"Fecha de Lanzamiento / Edición"*.
3. **Observaciones Internas:** Añade un campo `internal_notes` de tipo `fields.Html` para permitir guardar notas internas con texto enriquecido (negritas, listas, enlaces).

??? success "Solución del Mini-Reto"
    Añade los siguientes campos a la clase `LibraryBook` en `models/library_book.py`:
    ```python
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
    ```
    Tras añadirlos, reinicia el contenedor (`docker restart gestilibro_odoo18`), actualiza el módulo desde el menú de Aplicaciones y comprueba con `psql` que las nuevas columnas se han generado en la tabla `library_book`.

---

## 7. Referencias Oficiales

* [Odoo 18 Developer Documentation - Chapter 1: Architecture Overview](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/01_architecture.html)
* [Odoo 18 Developer Documentation - Chapter 2: A New Application](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/02_newapp.html)
* [Odoo 18 Developer Documentation - Chapter 3: Models And Basic Fields](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/03_basicmodel.html)
* [Odoo ORM API Reference: Fields](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/orm.html#fields)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 1

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_01_actualizar_lista_apps.png` | Ventana emergente "Actualizar lista de aplicaciones" en Odoo 18 con el botón activo. |
| `assets/images/ud05_02_modulo_gestilibro_apps.png` | Ficha del módulo GestiLibro en el catálogo de Aplicaciones mostrando el botón "Activar". |
| `assets/images/ud05_03_inspeccion_modelo_debug.png` | Formulario técnico del modelo `library.book` en *Ajustes > Técnico > Modelos* con las columnas visibles. |
