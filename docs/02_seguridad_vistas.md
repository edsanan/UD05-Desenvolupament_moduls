# Bloque 2: Seguridad y Primeras Vistas UI (Odoo 18)

---

## 1. Escenario y Objetivo de Negocio

En el bloque anterior creamos el modelo `library.book` y comprobamos que el ORM generó la tabla correspondiente en PostgreSQL. Sin embargo, al iniciar sesión en Odoo no podemos ver nuestros libros por ningún lado en la interfaz web.

¿Por qué ocurre esto?

1. **Seguridad por defecto:** En Odoo rige el principio de privilegios mínimos. Si un modelo no tiene concedidos permisos explícitos de acceso a través de un archivo CSV de seguridad, Odoo **oculta por completo** cualquier menú asociado o lanza un error de acceso (`AccessError`) para evitar fugas de información.
2. **Falta de componentes de interfaz:** Necesitamos indicarle al servidor qué acción de ventana (`act_window`) debe dispararse al pulsar sobre un menú, cómo debe verse la lista de libros y cómo debe estructurarse el formulario para editar cada ejemplar.

En este bloque completaremos el circuito visual y de seguridad para que los empleados de la librería puedan operar cómodamente:

```mermaid
flowchart TD
    A["Menú Principal (GestiLibro)"] --> B["Submenú (Catálogo > Libros)"]
    B --> C["Acción de Ventana (action_library_book)"]
    C --> D{"Comprobación de Seguridad"}
    D -->|"Sin Permiso (ir.model.access.csv)"| E["Acceso Denegado / Oculto"]
    D -->|"Con Permiso (Vendedor o Manager)"| F["Vista List (<list>)"]
    F -->|"Clic en un registro"| G["Vista Formulario (<form>)"]
    F <--> H["Vista Búsqueda y Filtros (<search>)"]
```

---

## 2. Mapa de Ficheros del Bloque 2

Para este bloque añadiremos archivos de seguridad y vistas en carpetas dedicadas dentro del módulo `gestilibro`:

```text
code/gestilibro/
├── __manifest__.py             # Actualizado: declaración de archivos XML y CSV
├── security/
│   ├── res_groups.xml          # Definición de roles: Vendedor vs Responsable
│   └── ir.model.access.csv     # Matriz de permisos de lectura, escritura, creación y borrado
└── views/
    ├── library_book_views.xml  # Vistas <list>, <form>, <search> y acción de ventana
    └── library_menus.xml       # Estructura de menús de la aplicación
```

---

## 3. Desarrollo Guiado Paso a Paso

Siguiendo la metodología del tutorial oficial de Odoo, intercalaremos explicaciones teóricas con **ejercicios guiados prácticos**. Deberás añadir elementos concretos a tu código para observar cómo responde la interfaz.

---

### Paso 1: Definición de Grupos y Roles de Seguridad (`res_groups.xml`)

En un entorno comercial como una librería existen distintos perfiles de empleados. No todos deben tener los mismos privilegios:

- **Vendedor / Dependiente:** Debe poder consultar el catálogo, registrar libros y editar datos básicos, pero no debería tener permiso para eliminar obras del histórico.
- **Responsable / Manager:** Administrador de la librería con permisos plenos (lectura, escritura, creación y borrado) y acceso exclusivo a notas internas o costes.

En Odoo los roles se representan mediante el modelo `res.groups`. Creamos el fichero `security/res_groups.xml`:

```xml title="code/gestilibro/security/res_groups.xml"
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Categoría de módulo para agrupar permisos en Ajustes > Usuarios -->
    <record id="module_category_library" model="ir.module.category">
        <field name="name">GestiLibro</field>
        <field name="description">Control de acceso y permisos para la gestión de librerías</field>
        <field name="sequence">20</field>
    </record>

    <!-- Grupo: Vendedor (hereda del usuario interno estándar base.group_user) -->
    <record id="group_library_user" model="res.groups">
        <field name="name">Vendedor</field>
        <field name="category_id" ref="module_category_library"/>
        <field name="implied_ids" eval="[(4, ref('base.group_user'))]"/>
    </record>

    <!-- Grupo: Responsable / Manager (hereda de Vendedor) -->
    <record id="group_library_manager" model="res.groups">
        <field name="name">Responsable / Manager</field>
        <field name="category_id" ref="module_category_library"/>
        <field name="implied_ids" eval="[(4, ref('group_library_user'))]"/>
        <field name="users" eval="[(4, ref('base.user_root')), (4, ref('base.user_admin'))]"/>
    </record>
</odoo>
```

#### Explicación de piezas clave:
- `implied_ids`: Permite la herencia de permisos. El grupo `group_library_manager` contiene al grupo `group_library_user` mediante la tupla especial de Odoo `(4, ref('id_externo'))`. Cualquier usuario asignado como Manager heredará automáticamente todos los permisos del Vendedor.
- `users`: Asignamos directamente los usuarios administradores del sistema (`base.user_admin` y `base.user_root`) al grupo Manager para garantizar que siempre tengamos acceso durante el desarrollo.

---

### Paso 2: Matriz de Permisos de Acceso (`ir.model.access.csv`)

Una vez definidos los grupos, debemos vincularlos con el modelo `library.book` especificando qué operaciones CRUD están permitidas. Esta configuración se realiza en un archivo CSV estandarizado denominado **`ir.model.access.csv`**.

Este archivo debe tener exactamente las siguientes **8 columnas**:

| Columna | Significado | Ejemplo en GestiLibro |
| :--- | :--- | :--- |
| `id` | Identificador externo único del registro de acceso. | `access_library_book_user` |
| `name` | Nombre descriptivo del permiso (libre, pero descriptivo). | `library.book.user` |
| `model_id:id` | Identificador técnico del modelo prefijado con `model_` (reemplazando `.` por `_`). | `model_library_book` |
| `group_id:id` | Identificador externo del grupo de seguridad (o vacío si es para todos). | `group_library_user` |
| `perm_read` | Permiso de lectura (1: permitido, 0: denegado). | `1` |
| `perm_write` | Permiso de edición/modificación. | `1` |
| `perm_create` | Permiso de creación de nuevos registros. | `1` |
| `perm_unlink` | Permiso de borrado físico del registro. | `0` (denegado a vendedores) |

Creamos el archivo:

```csv title="code/gestilibro/security/ir.model.access.csv"
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_library_book_user,library.book.user,model_library_book,group_library_user,1,1,1,0
access_library_book_manager,library.book.manager,model_library_book,group_library_manager,1,1,1,1
```

!!! info "Identificadores de Modelo en Odoo"
    Odoo genera automáticamente el identificador XML de cada modelo anteponiendo la palabra `model_` y sustituyendo los puntos por barras bajas. Por tanto, para `library.book`, su identificador siempre es **`model_library_book`**.

---

### Paso 3: Acciones de Ventana y Estructura de Menús

En Odoo, un menú no abre directamente una tabla; lo que hace es invocar una **Acción de Ventana** (`ir.actions.act_window`). La acción le indica al cliente web:

1. Qué modelo consultar (`res_model`).
2. En qué modos de visualización presentarlo (`view_mode`).

#### 3.1. Definir la Acción de Ventana

En `views/library_book_views.xml`, declaramos la acción:

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="action_library_book" model="ir.actions.act_window">
    <field name="name">Catálogo de Libros</field>
    <field name="res_model">library.book</field>
    <!-- ¡ATENCIÓN ODOO 18!: Se usa 'list,form' (está prohibido 'tree,form') -->
    <field name="view_mode">list,form</field>
    <field name="help" type="html">
        <p class="o_view_nocontent_smiling_face">
            ¡Registra el primer libro en el catálogo!
        </p>
        <p>
            Añade obras, gestiona precios, portadas e ISBNs para la librería.
        </p>
    </field>
</record>
```

#### 3.2. Declarar la Jerarquía de Menús

Creamos el fichero `views/library_menus.xml`:

```xml title="code/gestilibro/views/library_menus.xml"
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- 1. Menú Raíz (Aparece en la barra superior o lanzador de apps) -->
    <menuitem id="menu_library_root" 
              name="GestiLibro" 
              sequence="10"/>

    <!-- 2. Menú de Categoría Intermedio -->
    <menuitem id="menu_library_catalog" 
              name="Catálogo" 
              parent="menu_library_root" 
              sequence="10"/>

    <!-- 3. Menú de Acción (Al pulsar, ejecuta la acción de ventana) -->
    <menuitem id="menu_library_books" 
              name="Libros" 
              parent="menu_library_catalog" 
              action="action_library_book" 
              sequence="10"/>
</odoo>
```

#### 3.3. Actualizar el Manifiesto

En `__manifest__.py`, debemos declarar los archivos en la clave `'data'`. 

!!! warning "El orden de carga es crítico"
    Odoo lee los ficheros XML y CSV en orden secuencial estricto:
    
    1. Los grupos (`res_groups.xml`) deben cargarse **antes** que el CSV de accesos.
    2. Las acciones de ventana (`library_book_views.xml`) deben cargarse **antes** que los menús (`library_menus.xml`), ya que un `<menuitem action="action_library_book">` fallará con un error `External ID not found` si la acción no ha sido creada previamente.

```python title="code/gestilibro/__manifest__.py"
    'data': [
        'security/res_groups.xml',
        'security/ir.model.access.csv',
        'views/library_book_views.xml',
        'views/library_menus.xml',
    ],
```

---

### 🛠️ Ejercicio Guiado 2.1: Tu Primer Despliegue con Menús

1. Actualiza el módulo en Odoo desde la terminal o desde la interfaz:
   ```bash
   docker restart gestilibro_odoo18
   ```

2. Accede con el navegador a `http://localhost:8069`.
3. Ve a **Aplicaciones**, busca **GestiLibro** y pulsa en los tres puntos $\rightarrow$ **Actualizar**.
4. ¡Comprueba que ahora aparece el menú **GestiLibro** en la barra superior con el submenú **Catálogo $\rightarrow$ Libros**!

![Menú de GestiLibro visible en la barra superior](assets/images/ud05_04_menu_gestilibro.png "Menú GestiLibro con el submenú Catálogo > Libros")

!!! tip "Captura requerida: `assets/images/ud05_04_menu_gestilibro.png`"
    **Qué debe mostrar la imagen:** Interfaz de Odoo 18 con el menú superior "GestiLibro" desplegado y la opción "Libros" accesible.

---

### Paso 4: La Vista de Lista en Odoo 18 (Adiós a `<tree>`, bienvenida a `<list>`)

Hasta Odoo 17, las vistas tabulares se declaraban con la etiqueta `<tree>`. **En Odoo 18, la etiqueta `<tree>` ha sido eliminada por completo en favor de `<list>`**. Si utilizas `<tree>`, Odoo 18 emitirá una advertencia o fallará la validación del esquema XML.

Además, en Odoo 18 disponemos de:

- **Decoradores CSS condicionales:** Atributos como `decoration-danger="..."`, `decoration-warning="..."`, `decoration-muted="..."` evaluados mediante expresiones Python directas.
- **Columnas opcionales:** Atributo `optional="show"` (visible pero desactivable por el usuario) u `optional="hide"` (oculta por defecto, pero activable con el selector de columnas de la esquina superior derecha).
- **Widget `badge`:** Muestra estados con pastillas de colores atractivas.

Declaramos la vista en `views/library_book_views.xml`:

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="view_library_book_list" model="ir.ui.view">
    <field name="name">library.book.list</field>
    <field name="model">library.book</field>
    <field name="arch" type="xml">
        <list string="Libros" 
              decoration-danger="state == 'sold_out'" 
              decoration-muted="state == 'discontinued'">
            <field name="name" string="Título"/>
            <field name="isbn"/>
            <field name="genre"/>
            <field name="publication_year" optional="show"/>
            <field name="pages" optional="hide"/>
            <field name="cost_price" optional="hide"/>
            <field name="list_price"/>
            <field name="state" 
                   widget="badge" 
                   decoration-success="state == 'available'" 
                   decoration-warning="state == 'sold_out'" 
                   decoration-danger="state == 'discontinued'"/>
        </list>
    </field>
</record>
```

---

### ✍️ Tu turno: Ejercicio Guiado 2.2 (Ampliando la Vista List)

> **Reto interactivo para el alumno:**
> Queremos que los dependientes puedan ver la **fecha de edición** de la obra, pero que no recargue la vista por defecto.
> 
> 1. Añade a la vista `<list>` el campo `edition_date` configurado como **oculto opcional** (`optional="hide"`).
> 2. Haz que las filas cuyo precio de venta sea superior a 40 euros se resalten en azul mediante el decorador `decoration-info="list_price &gt; 40"`. *(Recuerda que en XML el operador mayor que `>` debe escaparse como `&gt;`)*.

??? success "Ver solución del Ejercicio 2.2"
    Modifica la etiqueta `<list>` y añade el campo dentro de `views/library_book_views.xml`:
    ```xml
    <list string="Libros" 
          decoration-info="list_price &gt; 40"
          decoration-danger="state == 'sold_out'" 
          decoration-muted="state == 'discontinued'">
        <!-- ... otros campos ... -->
        <field name="edition_date" optional="hide"/>
    </list>
    ```

![Vista de Lista de libros con decoradores de color](assets/images/ud05_05_vista_lista_libros.png "Vista list en Odoo 18 mostrando insignias de estado y selector de columnas")

!!! tip "Captura requerida: `assets/images/ud05_05_vista_lista_libros.png`"
    **Qué debe mostrar la imagen:** La vista de lista con al menos 2 o 3 libros creados, donde se aprecien los colores de estado y el desplegable de columnas activables.

---

### Paso 5: La Vista Formulario (`<form>`) y Maquetación con Pestañas

Cuando el usuario hace clic sobre un libro o pulsa en **Nuevo**, Odoo abre la vista formulario (`<form>`). Una buena vista formulario en Odoo sigue un diseño visual estándar:

1. `<sheet>`: Simula una hoja de papel centrada en la pantalla.
2. Portada en la esquina superior derecha (`widget="image" class="oe_avatar"`).
3. Título en tamaño grande (`<div class="oe_title"><h1>...</h1></div>`).
4. Bloques en dos columnas (`<group><group>...</group><group>...</group></group>`).
5. Pestañas inferiores con `<notebook>` y `<page>`.
6. **Seguridad a nivel de vista:** Ocultar pestañas confidenciales mediante el atributo `groups="..."`.

Implementamos la vista formulario en `views/library_book_views.xml`:

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="view_library_book_form" model="ir.ui.view">
    <field name="name">library.book.form</field>
    <field name="model">library.book</field>
    <field name="arch" type="xml">
        <form string="Libro">
            <sheet>
                <!-- 1. Portada del libro como imagen destacada (avatar) -->
                <field name="cover_image" widget="image" class="oe_avatar"/>

                <!-- 2. Encabezado principal: Título de la obra -->
                <div class="oe_title">
                    <label for="name" string="Título de la Obra"/>
                    <h1>
                        <field name="name" placeholder="Ej. El ingenioso hidalgo Don Quijote de la Mancha"/>
                    </h1>
                </div>

                <!-- 3. Formulario a dos columnas -->
                <group>
                    <group string="Identificación y Clasificación">
                        <field name="isbn" placeholder="978-84-376-0494-7"/>
                        <field name="genre"/>
                        <field name="state"/>
                        <field name="active" invisible="1"/>
                    </group>
                    <group string="Datos Económicos y Edición">
                        <field name="list_price"/>
                        <field name="cost_price"/>
                        <field name="publication_year"/>
                    </group>
                </group>

                <!-- 4. Pestañas inferiores para contenido extenso -->
                <notebook>
                    <page string="Sinopsis" name="description">
                        <field name="description" placeholder="Resumen del argumento..."/>
                    </page>
                    <page string="Detalles Técnicos" name="edition_details">
                        <group>
                            <field name="pages"/>
                            <field name="edition_date"/>
                        </group>
                    </page>
                    <!-- Esta pestaña solo será visible para el grupo Responsable / Manager -->
                    <page string="Observaciones Internas" 
                          name="internal_notes" 
                          groups="library.group_library_manager">
                        <field name="internal_notes" placeholder="Notas privadas de la librería..."/>
                    </page>
                </notebook>
            </sheet>
        </form>
    </field>
</record>
```

#### Novedades de sintaxis en Odoo 18:
- **Adiós a `attrs`:** En versiones previas a Odoo 17 se usaba `attrs="{'invisible': [('state', '=', 'sold_out')]}"`. En Odoo 18 se utilizan expresiones directas de Python:  
  `invisible="state == 'sold_out'"` o `readonly="state != 'available'"`.

- `class="oe_avatar"`: Estilo CSS nativo de Odoo que flota el campo de imagen a la derecha con bordes redondeados y sombra.

---

### ✍️ Tu turno: Ejercicio Guiado 2.3 (Comprobación de Seguridad en la Vista)

> **Reto interactivo para el alumno:**
> 1. Inicia sesión con el usuario administrador (que pertenece al grupo Manager). Abre un libro y confirma que la pestaña *"Observaciones Internas"* está visible.
> 2. Crea un nuevo usuario en **Ajustes $\rightarrow$ Usuarios**, llámalo *"Vendedor Prueba"*, y asígnale en la sección GestiLibro únicamente el rol de **Vendedor**.
> 3. Abre una ventana de incógnito en tu navegador, inicia sesión como *"Vendedor Prueba"* y accede a un libro.
> 4. **Comprobación:** ¿Aparece la pestaña *"Observaciones Internas"*? ¿Permite Odoo a este usuario borrar el libro con la opción *Acción $\rightarrow$ Suprimir*? (Debería lanzar un error de denegación de permisos).

![Vista Formulario completa de un libro](assets/images/ud05_06_vista_formulario_libro.png "Formulario del libro con avatar, dos columnas y pestañas de notebook")

!!! tip "Captura requerida: `assets/images/ud05_06_vista_formulario_libro.png`"
    **Qué debe mostrar la imagen:** Formulario de un libro completo con título en grande, portada cargada a la derecha, datos en 2 columnas y las pestañas visibles.

---

### Paso 6: Filtros y Agrupaciones con la Vista de Búsqueda (`<search>`)

La vista `<search>` controla la caja de búsqueda superior derecha del cliente web. Permite:

1. Buscar registros por coincidencia de texto en campos concretos (`<field name="..."/>`).
2. Aplicar **filtros predefinidos** basados en dominios ORM (`<filter domain="[...]"/>`).
3. Crear **agrupaciones dinámicas** (*group by*) para organizar la lista en acordeones desplegables.

Añadimos la vista de búsqueda en `views/library_book_views.xml`:

```xml title="code/gestilibro/views/library_book_views.xml"
<record id="view_library_book_search" model="ir.ui.view">
    <field name="name">library.book.search</field>
    <field name="model">library.book</field>
    <field name="arch" type="xml">
        <search string="Buscar Libros">
            <!-- 1. Búsqueda por texto directo -->
            <field name="name" string="Título"/>
            <field name="isbn"/>

            <!-- 2. Filtros de Dominio predefinidos -->
            <filter string="Disponibles" name="filter_available" domain="[('state', '=', 'available')]"/>
            <filter string="Agotados" name="filter_sold_out" domain="[('state', '=', 'sold_out')]"/>
            <separator/>
            <!-- Permite consultar registros que han sido archivados (active=False) -->
            <filter string="Archivados" name="filter_archived" domain="[('active', '=', False)]"/>

            <!-- 3. Agrupaciones desplegables -->
            <group expand="0" string="Agrupar por">
                <filter string="Género Literario" name="group_by_genre" context="{'group_by': 'genre'}"/>
                <filter string="Estado" name="group_by_state" context="{'group_by': 'state'}"/>
                <filter string="Año de Publicación" name="group_by_year" context="{'group_by': 'publication_year'}"/>
            </group>
        </search>
    </field>
</record>
```

#### Activar un Filtro por Defecto en la Acción:
¿Te gustaría que al abrir el catálogo de libros solo se muestren los libros disponibles sin que el usuario tenga que filtrar manualmente? Podemos configurar el contexto de la acción de ventana:

```xml
<field name="context">{'search_default_filter_available': 1}</field>
```

Prefijando con `search_default_` el atributo `name` de cualquier `<filter>`, Odoo lo activará de forma automática al abrir la pantalla.

![Búsqueda, filtros y agrupación en Odoo 18](assets/images/ud05_07_filtros_agrupaciones_search.png "Barra de búsqueda con filtros predefinidos y grupos activos")

!!! tip "Captura requerida: `assets/images/ud05_07_filtros_agrupaciones_search.png`"
    **Qué debe mostrar la imagen:** Desplegable de filtros activos en la barra de búsqueda mostrando el filtro "Disponibles" y la agrupación por "Género Literario".

---

## 4. Ciclo de Despliegue y Verificación Rápida

Cuando solo modificamos archivos de vistas XML o CSV, **no siempre es necesario reiniciar el contenedor de Docker**. Podemos forzar a Odoo a actualizar el módulo directamente desde la línea de comandos:

```bash
docker exec -it gestilibro_odoo18 odoo -d postgres -u library --stop-after-init
```

Parámetros utilizados:

- `-d postgres`: Especifica la base de datos de destino.
- `-u library`: Actualiza (*upgrade*) el módulo `library` (enlazado como `gestilibro`).
- `--stop-after-init`: Ejecuta la actualización de las vistas y esquemas en PostgreSQL y se detiene sin dejar el proceso en ejecución bloqueando el puerto.

Tras ejecutarlo, refresca la página con `F5` o `Ctrl+Shift+R` en tu navegador.

---

## 5. Errores Frecuentes y Depuración (Troubleshooting)

| Error / Mensaje | Causa Frecuente | Solución |
| :--- | :--- | :--- |
| **`AssertionError: Element <tree> is deprecated in Odoo 18`** | Estás usando la etiqueta obsoleta `<tree>` en lugar de `<list>`. | Reemplaza `<tree>` por `<list>` y `</tree>` por `</list>`. Revisa también que la acción de ventana use `view_mode="list,form"`. |
| **`ParseError: External ID not found: action_library_book`** | El fichero `library_menus.xml` se ha declarado en `__manifest__.py` antes que `library_book_views.xml`. | En `'data'`, coloca siempre las vistas y acciones antes que los menús que hacen referencia a ellas. |
| **El menú no aparece para los vendedores** | La regla en `ir.model.access.csv` no tiene permisos de lectura (`perm_read = 0`) o tiene un error de sintaxis en el nombre del grupo. | Comprueba que el archivo CSV tiene `1,1,1,0` y que el identificador del grupo coincide exactamente con `group_library_user`. |
| **Error al cargar CSV: `_csv.Error: line contains NULL byte` o campos descolocados** | Espacios en blanco accidentales entre las comas del encabezado del CSV. | Asegúrate de que la cabecera sea exactamente: `id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink` sin espacios. |

---

## 6. Mini-Retos de Ampliación de Fin de Bloque

Practica los conceptos aprendidos con estos dos retos complementarios:

1. **Sumatorio Total de Catálogo:** En las vistas `<list>`, Odoo permite calcular automáticamente el total de una columna numérica añadiendo el atributo `sum="Etiqueta"`. Añade a la columna `list_price` el atributo `sum="Valor Total PVP"`. Comprueba cómo aparece una fila de totales al pie de la tabla.
2. **Filtro de Libros Extensos:** Crea un nuevo filtro en `<search>` llamado *"Libros Extensos (+500 págs)"* con el dominio `[('pages', '&gt;', 500)]`.
3. **Agrupación por Disponibilidad:** Añade una nueva agrupación para organizar el catálogo según su estado (`state`).

??? success "Solución a los Mini-Retos del Bloque 2"
    1. En `views/library_book_views.xml` (vista `<list>`):
       ```xml
       <field name="list_price" sum="Valor Total PVP"/>
       ```

    2. En `views/library_book_views.xml` (vista `<search>`):
       ```xml
       <filter string="Libros Extensos (+500 págs)" 
               name="filter_long_books" 
               domain="[('pages', '&gt;', 500)]"/>
       ```

    3. En `views/library_book_views.xml` (dentro del `<group expand="0" string="Agrupar por">` de `<search>`):
       ```xml
       <filter string="Estado" name="group_by_state" context="{'group_by': 'state'}"/>
       ```

---

## 7. Referencias Oficiales

- [Odoo 18 Developer Documentation - Chapter 4: Security - A Brief Introduction](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/04_securityintro.html)
- [Odoo 18 Developer Documentation - Chapter 5: Finally, Some UI To Play With](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/05_firstui.html)
- [Odoo 18 Developer Documentation - Chapter 6: Basic Views](https://www.odoo.com/documentation/18.0/es/developer/tutorials/server_framework_101/06_basicviews.html)
- [Odoo View Architectures Reference (List, Form, Search)](https://www.odoo.com/documentation/18.0/es/developer/reference/backend/views.html)

---

## 📸 Checklist de Capturas de Pantalla del Bloque 2

| Archivo de Imagen | Resolución / Estado esperado |
| :--- | :--- |
| `assets/images/ud05_04_menu_gestilibro.png` | Menú superior desplegable de Odoo 18 mostrando "GestiLibro > Catálogo > Libros". |
| `assets/images/ud05_05_vista_lista_libros.png` | Vista tabular `<list>` con libros reales, etiquetas badge y decoradores de color. |
| `assets/images/ud05_06_vista_formulario_libro.png` | Formulario estructurado con portada en formato avatar, 2 columnas y pestañas inferiores. |
| `assets/images/ud05_07_filtros_agrupaciones_search.png` | Barra de búsqueda de Odoo 18 con los filtros predefinidos y grupos de clasificación visibles. |
