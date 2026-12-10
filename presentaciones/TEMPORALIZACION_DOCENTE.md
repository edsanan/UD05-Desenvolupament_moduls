# Planificación y Temporalización Docente — UD 05: Desarrollo de Módulos en Odoo 18

**Módulo Profesional:** Sistemas de Gestión Empresarial (SGE)  
**Ciclo Formativo:** 2º CFGS Desarrollo de Aplicaciones Multiplataforma (DAM)  
**Proyecto Hilo Conductor:** GestiLibro (`library`)  
**Temporalización Global:** **8 sesiones dobles de 2 horas lectivas (110 minutos cada una) = 16 horas lectivas totales** (~3–4 semanas de clase)

---

## 1. Criterios de Temporalización para 2º de Grado Superior

El alumnado de 2º DAM ya domina Python/Java, SQL relacional, HTML/XML y el modelo cliente-servidor HTTP. Por tanto, el ritmo no debe detenerse en programación básica, sino centrarse en **el patrón arquitectónico de Odoo 18** y en la **práctica iterativa inmediata**:

- **Bloques 1, 2, 4 y 5:** 1 sesión doble (110 min) cada uno.
- **Bloque 3 (Relaciones ORM y Lógica):** dividido en **2 sesiones dobles** (Sesión 3: Relaciones + Stock; Sesión 4: Compute, Onchange, Botones y Restricciones) por densidad conceptual (cubre 4 capítulos oficiales de Odoo).
- **Bloque 6 (API REST):** dividido en **2 sesiones dobles** (Sesión 7: Fundamentos REST, `auth='bearer'`, CORS y CRUD de Libros; Sesión 8: Pedidos relacionales, consumo desde apps externas y guía para el proyecto interdisciplinar).

### Estructura estándar de cada sesión (110 minutos)

| Franja | Duración | Actividad | Objetivo pedagógico |
| :--- | :---: | :--- | :--- |
| **Bloque A** | 10 min | Gancho / Repaso de la sesión anterior | Contextualizar el problema de negocio real y arrancar el entorno Docker. |
| **Bloque B** | 30–35 min | Explicación + Demo en vivo + Micro-reto (5 min) | Introducir la sintaxis exacta de Odoo 18 y provocar debate técnico antes de programar. |
| **Bloque C** | 55–65 min | Práctica guiada en el puesto + Mini-retos | Codificar sobre GestiLibro, probar en navegador/terminal y depurar errores reales. |
| **Bloque D** | 10 min | Puesta en común y cierre | Verificar el hito de la sesión y anticipar la conexión con la siguiente clase. |

> **Uso de las presentaciones:** Todas las diapositivas están en esta misma carpeta (`presentaciones/sesion_0X_*.html`) construidas con Reveal.js. Pulsa **`S`** en clase para abrir la **Vista del Orador** con cronómetro y notas privadas.

---

## 2. Guion Resumido por Sesión y Solucionario de Micro-Retos

### Sesión 1 (110 min) — Bloque 1: Arquitectura Multitier y Primer Modelo ORM
- **Presentación:** `sesion_01_arquitectura_modelo.html`
- **Hito verificable:** Módulo `library` instalado en Odoo 18 y tabla `library_book` verificada con `psql \d library_book`.
- **Distribución:** 0–10' (Pregunta gancho + arquitectura 3 capas) · 10–40' (Anatomía del addon, `__manifest__.py`, `models.Model` + Micro-reto) · 40–100' (Despliegue Docker, creación de `library.book` y Mini-reto de `pages`, `edition_date`, `internal_notes`) · 100–110' (Verificación en `?debug=1` y cierre).
- **Solución del Micro-reto:** Un archivo Python nuevo en `models/` sin importar en `models/__init__.py` nunca es cargado por Odoo → no se crea la tabla; además, cualquier cambio en `.py` exige `docker restart` + actualización `-u library`.

### Sesión 2 (110 min) — Bloque 2: Seguridad, Menús y Primeras Vistas UI
- **Presentación:** `sesion_02_seguridad_vistas.html`
- **Hito verificable:** Menú *GestiLibro → Catálogo → Libros* visible, vistas `<list>`, `<form>` y `<search>` operativas y verificación en ventana de incógnito con el usuario *Vendedor Prueba*.
- **Distribución:** 0–10' (Repaso y por qué no aparece ningún menú tras el Bloque 1) · 10–40' (Grupos, CSV `model_library_book`, orden en `'data'`, `<list>` vs `<tree>` + Micro-reto) · 40–100' (Ejercicios Guiados 2.1, 2.2 y 2.3 + prueba de seguridad en incógnito) · 100–110' (Repaso de `invisible="..."` y cierre).
- **Solución del Micro-reto:** Si `library_menus.xml` va antes que `library_book_views.xml` en `'data'`, Odoo lanza `ParseError: External ID not found: action_library_book`. Y el ID del modelo en el CSV siempre es `model_` + `_name` con puntos cambiados por `_` (`model_library_book`).

### Sesión 3 (110 min) — Bloque 3A: Relaciones ORM y Stock Multitienda
- **Presentación:** `sesion_03_relaciones_orm.html`
- **Hito verificable:** Autores, editoriales y tiendas creados, con la pestaña *Stock por Tienda* editable en línea (`editable="bottom"`).
- **Distribución:** 0–10' (Problema de negocio: un catálogo real no es una tabla plana) · 10–40' (Regla del punto de vista en `Many2one`/`Many2many`/`One2many`, `ondelete`, modelo intermedio `library.store.stock` + Micro-reto) · 40–100' (Implementación de modelos, permisos CSV y Ejercicios Guiados 3.1 y 3.2) · 100–110' (Inspección `\dt library_*` en PostgreSQL).
- **Solución del Micro-reto:** En Odoo la relación se nombra *desde el modelo donde se declara el campo*: muchos libros → una editorial (`Many2one`), un libro → muchas líneas de stock (`One2many`), muchos libros ↔ muchos autores (`Many2many`). Además, el CamelCase (`class LibraryStoreStock`) es solo de Python (PEP 8); Odoo identifica el modelo exclusivamente por `_name = 'library.store.stock'`.

### Sesión 4 (110 min) — Bloque 3B: Lógica de Negocio, Botones y Restricciones
- **Presentación:** `sesion_04_logica_restricciones.html`
- **Hito verificable:** Pedido confirmado descontando stock físico de la tienda y modal `ValidationError` disparado al forzar coste > PVP o ISBN inválido.
- **Distribución:** 0–10' (Repaso de tablas creadas y necesidad de automatizar cálculos) · 10–40' (`@api.depends` y `store=True`, `@api.onchange`, botones `type="object"`, `_sql_constraints` vs `@api.constrains` + Micro-reto) · 40–100' (Ejercicios Guiados 3.3 y 3.4 + Mini-retos de descuento `discount` y restauración de stock al cancelar) · 100–110' (Cierre y advertencia sobre `widget="percentage"`).
- **Solución del Micro-reto:** `@api.onchange` solo se ejecuta en la interfaz web al editar un formulario (no en llamadas RPC/API ni en `create()`), mientras que `@api.depends` y `@api.constrains` actúan siempre en el servidor ORM.

### Sesión 5 (110 min) — Bloque 4: UX Avanzada, Stat Buttons y Vista Kanban
- **Presentación:** `sesion_05_ux_kanban.html`
- **Hito verificable:** Vista Kanban nativa de Odoo 18 con 3 columnas expandidas (`group_expand=True`), selector de color, arrastre entre estados, reordenación `handle` y Stat Buttons funcionales.
- **Distribución:** 0–10' (Comparativa visual entre una tabla plana y un tablero Kanban profesional) · 10–40' (`_order`/`handle`, widgets `priority`/`monetary`/`percentage`, `column_invisible="1"`, Stat Buttons y arquitectura Kanban Odoo 18 `card`/`menu`/`kanban_color_picker` + Micro-reto) · 40–100' (Ejercicios Guiados 4.1 a 4.4 + Mini-retos) · 100–110' (Cierre).
- **Solución del Micro-reto:** Si en `<list>` ponemos `invisible="1"` sobre `currency_id`, se oculta el dato pero queda la columna vacía; en Odoo 18 debe usarse `column_invisible="1"`. Y en Kanban, sin `group_expand=True` en `state`, las columnas sin libros desaparecen impidiendo el drag & drop.

### Sesión 6 (110 min) — Bloque 5: Herencia, Chatter y Facturación Real
- **Presentación:** `sesion_06_herencia_facturacion.html`
- **Hito verificable:** Pestaña *GestiLibro* en Contactos, descuento automático del 10% a socios, bloqueo de borrado `unlink()` con `super()`, Chatter activo y factura real contabilizada en `account.move`.
- **Distribución:** 0–10' (Por qué jamás se modifica el código fuente del núcleo de Odoo) · 10–45' (Tipos de `_inherit`, `super()`, `<xpath>`, `<chatter/>` con `Markup`, `account.move` con `Command.create()` + Micro-reto) · 45–100' (Ejercicios Guiados 5.1, 5.2 y 5.3 + prueba de columna opcional `Desc.%` en factura) · 100–110' (Buenas prácticas Cap. 15 y cierre).
- **Solución del Micro-reto:** En `message_post(body=...)`, Odoo 18 escapa strings normales por XSS → requiere `markupsafe.Markup(...)`. Y en `unlink()`, olvidar `return super().unlink()` hace que el registro nunca se borre.

### Sesión 7 (110 min) — Bloque 6A: API REST en Odoo 18 (Fundamentos y CRUD)
- **Presentación:** `sesion_07_api_rest_crud.html`
- **Hito verificable:** Clave API generada en Odoo 18 y ciclo completo `GET` público, `401`, `POST 201`, `409` duplicado, `PATCH 200`, `DELETE 200` y `403` con token de Vendedor.
- **Distribución:** 0–10' (Puente con el proyecto de la otra asignatura: Odoo como backend Headless) · 10–45' (`type='http'` vs `type='json'`, `auth='bearer'` nativo de Odoo 18, CORS `OPTIONS`, `csrf=False`, whitelist y `cr.rollback()` + Micro-reto) · 45–100' (Generación de Clave API, implementación de `api_controller.py` y Ejercicio Guiado 6.1 con `curl`) · 100–110' (Revisión de códigos HTTP y cierre).
- **Solución del Micro-reto:** Si ponemos `GET` y `POST` en dos métodos separados con la misma URL `/api/v1/books`, el preflight `OPTIONS` solo devuelve `GET` en `Access-Control-Allow-Methods` y el navegador bloquea el `POST`. Agrupar `methods=['GET', 'POST']` en la misma ruta resuelve CORS limpiamente.

### Sesión 8 (110 min) — Bloque 6B: API Relacional y Consumo desde Apps Externas
- **Presentación:** `sesion_08_api_rest_proyectos.html`
- **Hito verificable:** Pedido con líneas creado y confirmado vía `POST /api/v1/orders` y `/confirm`, y petición funcionando desde cliente JS (`fetch`) o Postman.
- **Distribución:** 0–10' (Repaso de los códigos `201/400/401/403/404/409`) · 10–35' (Envío de relaciones `One2many` con `Command.create`, invocación de métodos de negocio, cliente `fetch` y truco `10.0.2.2` en Android + Receta en 5 pasos) · 35–100' (Ejercicio Guiado 6.2 + Mini-retos de `/api/v1/authors` y `/orders/<id>/invoice` + diseño de endpoints para su proyecto de la otra asignatura) · 100–110' (Evaluación final de la UD 05 y cierre).
- **Solución del Micro-reto:** Desde el emulador de Android, `localhost` apunta al propio teléfono virtual; para llegar al Odoo del host hay que usar `http://10.0.2.2:8069/api/v1/...`. Y si el servidor tiene varias bases de datos en PostgreSQL, es imprescindible configurar `--db-filter=^nombre_bd$`.

---

## 3. Pautas de Atención a la Diversidad en 2º DAM

- **Alumnado con ritmo más pausado:** Facilitar el esquema base de cada modelo desde el repositorio `code/gestilibro/` para que se centren en completar los retos guiados (`✍️ Tu turno`) sin atascarse en errores tipográficos de XML o sangrado.
- **Alumnado con ritmo avanzado:** Proponer los **Mini-Retos de Fin de Bloque** de cada tema y, en la Sesión 8, retarles a conectar una mini-página HTML+JS con `fetch` o su propia app de otra asignatura directamente contra `http://localhost:8069/api/v1/books`.
