# 01. Instalación de Módulos No Oficiales: La OCA

---

## 1. Introducción al Ecosistema OCA

### 1.1. ¿Qué es la Odoo Community Association?
La **Odoo Community Association (OCA)** es una organización sin ánimo de lucro fundada para preservar la naturaleza abierta de Odoo, coordinar el trabajo colectivo de empresas implantadoras y garantizar estándares de calidad independientes de *Odoo S.A.*

Para un desarrollador DAM, la OCA aporta:
- **El estándar de la comunidad:** Más de 2.000 módulos mantenidos bajo licencias libres (LGPL-3 y AGPL-3).
- **Calidad y auditoría:** Cada módulo pasa por integración continua (CI), comprobaciones PEP 8 (`flake8`) y revisiones por pares (*peer-review*).
- **Localización española (`l10n-spain`):** La adaptación legal y tributaria en España (Facturae, TicketBAI, modelos AEAT 303/347/390 y soporte de la banca española mediante Norma 43/SEPA) se mantiene activamente en sus repositorios.

### 1.2. Clasificación de Procedencia del Software
Antes de incorporar extensiones a un ERP, es fundamental distinguir su origen:

| Origen | Fuente | Nivel de Auditoría | Mantenimiento y Migración |
|:--- |:--- |:--- |:--- |
| **Oficial Core** | Odoo S.A. (incluido en la imagen base) | Alta (mantenido por el fabricante) | Soporte de migración oficial entre versiones. |
| **OCA** | Repositorios GitHub temáticos | Muy alta (código abierto, revisado, modular) | Migraciones comunitarias ordenadas por ramas (`16.0`, `17.0`, `18.0`). |
| **Odoo Apps Store** | Desarrolladores independientes / Terceros | Variable (desde excelente hasta código opaco) | Frecuente abandono entre versiones y riesgo de código cerrado u ofuscado. |

---

## 2. Arquitectura de Módulos y Rutas de Búsqueda

### 2.1. Anatomía Interna de un Módulo
Cualquier módulo de Odoo se organiza como un paquete de Python con una estructura estándar:

```text
nombre_modulo/
├── __init__.py           # Importa los paquetes Python internos
├── __manifest__.py       # Metadatos del módulo, dependencias y vistas XML
├── models/               # Clases del ORM en Python (models.Model)
├── views/                # Vistas de interfaz en XML (form, tree/list, kanban, menús)
├── security/             # Control de accesos (ir.model.access.csv y reglas de registro)
└── static/               # Ficheros web estáticos (imágenes, CSS, componentes OWL)
```

En el archivo `__manifest__.py`, la clave `'installable': True` indica que el módulo puede registrarse en el sistema, y la lista `'depends'` declara los módulos que deben estar instalados previamente en la base de datos para garantizar su funcionamiento.

### 2.2. El Parámetro `addons_path`
Al arrancar, Odoo examina las rutas configuradas en `addons_path`. En nuestro despliegue con Docker:
1. **Módulos Core:** Se encuentran dentro de la imagen oficial en `/usr/lib/python3/dist-packages/odoo/addons`.
2. **Módulos Externos:** Se montan desde el anfitrión en `/mnt/extra-addons`.

> **Importante:** Cada carpeta montada como ruta de complementos debe contener directamente los módulos (las carpetas que contienen el fichero `__manifest__.py`). Si clonas un repositorio temático de la OCA que agrupa 30 submódulos, Odoo debe tener acceso al directorio que los contiene directamente.

---

## 3. Despliegue con Docker Compose en el Aula

### 3.1. Estructura de Directorios del Proyecto
Partiendo de nuestro archivo `docker-compose.yml`, donde mapeamos `./volumesOdoo/addons` hacia `/mnt/extra-addons`, organizamos el espacio de trabajo de la siguiente forma:

```text
mi-proyecto-odoo/
├── docker-compose.yml
└── volumesOdoo/
    ├── dataPostgreSQL/       <-- Datos persistentes de PostgreSQL 15
    └── addons/               <-- Módulos externos montados en /mnt/extra-addons
        ├── mi_modulo_dam/    <-- Módulo propio desarrollado en clase
        └── oca_server_tools/ <-- Subdirectorio o repositorio clonado de la OCA
```![Estructura de directorios de un módulo](assets/images/01_estructura_addons_arbol.png "Estructura de directorios del proyecto")

### 3.2. Descarga de Módulos mediante Git
Para incorporar un repositorio temático de la OCA seleccionando la rama de Odoo 18:

```bash
# 1. Acceder al directorio mapeado en el docker-compose.yml
cd volumesOdoo/addons

# 2. Clonar únicamente la rama 18.0 con profundidad 1 (sin historial completo)
git clone -b 18.0 --depth 1 [https://github.com/OCA/server-tools.git](https://github.com/OCA/server-tools.git) oca_server_tools
```

### 3.3. Permisos en el Entorno de Trabajo
En nuestro `docker-compose.yml`, el contenedor corre con `user: root`. Esto evita problemas de lectura interna, pero si creas o editas ficheros desde el editor del host (por ejemplo, VS Code), es recomendable mantener permisos abiertos en la carpeta de complementos:

```bash
sudo chmod -R 777./volumesOdoo/addons
```

---

## 4. Instalación y Activación en Odoo 18

### 4.1. Activación del Modo Desarrollador
Odoo no muestra las herramientas técnicas de actualización por defecto:
1. Accede a **Ajustes** (*Settings*).
2. Desplázate hasta el final de la página y pulsa en **Activar el modo de desarrollador**.
3. Comprueba que aparece el icono del escarabajo en la barra superior.![Enlace de activación del modo desarrollador](assets/images/02_activar_modo_desarrollador.png "Activación del modo desarrollador")

### 4.2. Actualización de la Lista de Aplicaciones
Odoo almacena el inventario de módulos disponibles en la tabla `ir_module_module`. Tras descargar código nuevo en disco, es necesario refrescar ese catálogo:
1. Dirígete a la aplicación **Aplicaciones** en el menú principal.
2. En el submenú superior, pulsa sobre **Actualizar lista de aplicaciones** (*Update Apps List*).
3. Confirma la acción en la ventana modal. Odoo escaneará todas las carpetas disponibles en `/mnt/extra-addons`.![Actualizar lista de aplicaciones](assets/images/03_actualizar_lista_aplicaciones.png "Actualizar lista de aplicaciones")

### 4.3. Búsqueda e Instalación
1. En la barra de búsqueda de **Aplicaciones**, elimina el filtro por defecto **"Aplicaciones"** (muchos módulos técnicos de la OCA están marcados como herramientas secundarias).
2. Escribe el nombre técnico del módulo (por ejemplo, `date_range`).
3. Haz clic en el botón **Activar**. Odoo ejecutará las migraciones del ORM, creará las tablas necesarias en PostgreSQL y cargará las vistas XML.![Búsqueda en el catálogo de aplicaciones](assets/images/04_modulo_web_dark_mode_activar.png "Búsqueda en el catálogo de aplicaciones")

---

## 5. Resolución de Incidencias Comunes

### 5.1. Librerías de Python Faltantes (`ModuleNotFoundError`)
Algunos módulos de la OCA hacen uso de paquetes de Python externos que no vienen incluidos en la imagen `odoo:18`.

Al ejecutar el contenedor con `user: root`, podemos instalar dependencias en caliente dentro del contenedor en ejecución:

```bash
# Ejemplo de instalación de una librería dentro del contenedor web
docker compose exec web pip3 install phonenumbers pandas
```

### 5.2. Diagnóstico de Fallos y Registros
Si un módulo causa un error en el arranque o la interfaz web se bloquea:
1. Consulta las trazas completas del servicio:
   ```bash
   docker compose logs -f web
   ```
2. **Error `Unmet Dependencies`:** El módulo requiere otra extensión listada en `'depends'` que aún no se encuentra instalada o descargada.
3. **El módulo no aparece en el listado:** Verifica que la carpeta del módulo contiene directamente su fichero `__manifest__.py`y que la ruta está correctamente enlazada en el volumen `./volumesOdoo/addons`.
