# Sales A2

Sistema de facturación/ventas en **Django 6** (app `billing`).

## Modelos

| Modelo           | Descripción                          |
|------------------|--------------------------------------|
| `Brand`          | Marcas de productos                  |
| `ProductGroup`   | Grupos/categorías de productos       |
| `Supplier`       | Proveedores (M2M con Product)        |
| `Product`        | Productos (FK a Brand/Group, M2M a Supplier) |
| `Customer`       | Clientes (con validación cédula EC)  |
| `CustomerProfile`| Perfil extendido del cliente         |
| `Invoice`        | Cabecera de factura                  |
| `InvoiceDetail`  | Líneas de factura                    |
| `Purchase`       | Cabecera de compra a proveedor       |
| `PurchaseDetail` | Líneas de compra                     |

Los totales de `Invoice` y `Purchase` se recalculan automáticamente en `save()` del modelo (subtotal, IVA 15%, total).

## Funcionalidades

### Dashboard (home)
- KPIs animados con contador progresivo (marcas, productos, clientes, facturas, compras)
- Gráfico donut animado del estado de inventario (stock saludable vs bajo stock)
- Tabla de facturas recientes
- Alertas de productos con stock bajo (&le;5)

### Búsqueda y filtros (productos)
Panel colapsable con controles específicos por tipo de dato — filtros básicos visibles, avanzados ocultos bajo toggle:

| Columna        | Tipo   | Control                          |
|----------------|--------|----------------------------------|
| Nombre         | texto  | input `icontains`                |
| Descripción    | texto  | input `icontains`                |
| Marca          | FK     | `<select>`                       |
| Grupo          | FK     | `<select>`                       |
| Proveedor      | M2M    | `<select>`                       |
| Precio         | rango  | min/max `number` step .01        |
| Stock          | rango  | min/max `number`                 |
| Estado         | bool   | Todos/Activo/Inactivo            |
| Creado         | fecha  | rango date picker                |
| Modificado     | fecha  | rango date picker                |

### Paginación
Navegación con First / Prev / Page X of Y / Next / Last, conservando filtros activos vía `querystring`.

### Exportación PDF / Excel
Mixin genérico `ExportListMixin` que respeta los filtros activos:
- **Excel** (`openpyxl`): encabezados resaltados, anchos automáticos, panel congelado.
- **PDF** (`reportlab`): horizontal, título, fecha, n.º registros, tabla con estilos.
- Admite relaciones (`brand.name`), M2M, propiedades y booleanos.
- Funciona en cualquier listado: Brands, Groups, Suppliers, Products, Customers, Invoices, Purchases.

### Selector de columnas (productos)
Modal que permite elegir qué columnas mostrar/ocultar en la tabla. Persistencia en `localStorage`.

### Facturación
- Creación con formset dinámico (agregar/eliminar líneas vía JavaScript)
- Validación de stock disponible antes de guardar
- Descuento automático de stock al crear
- Cálculo automático de subtotal, IVA (15%) y total
- Restauración de stock al eliminar una factura

### Compras
- Mismo patrón que facturación (formset dinámico, cálculo automático)
- Incremento de stock al registrar una compra
- Ajuste de stock al eliminar una compra (con suelo en 0)

### Modo Oscuro / Claro
- Botón de alternancia (🌙/☀️) en la topbar
- Persistencia vía `localStorage`
- Detecta preferencia del sistema (`prefers-color-scheme`)
- 7 colores de sección que se adaptan a ambos modos

### Diseño visual por secciones
Cada apartado tiene su propio color de acento, manteniendo coherencia visual:

| Sección     | Color de acento         |
|-------------|-------------------------|
| Panel       | Teal (`#2C6975`)        |
| Marcas      | Violeta (`#7C3AED`)     |
| Grupos      | Sky (`#0284C7`)         |
| Proveedores | Ámbar (`#D97706`)       |
| Productos   | Esmeralda (`#059669`)   |
| Clientes    | Rosa (`#DB2777`)        |
| Facturas    | Rose (`#E11D48`)        |
| Compras     | Índigo (`#4F46E5`)      |

### Datos semilla

| Comando | Descripción | Límite |
|---------|-------------|--------|
| `seed_products` | Crea marcas, grupos, proveedores y hasta 5 productos | 5 |
| `seed_customers` | Crea hasta 5 clientes con cédula EC válida | 5 |

También hay una migración de datos (`0004_seed_initial_data.py`) que siembra 3 marcas, 3 grupos y 3 proveedores.

### Animaciones
- Fade-in de página
- Contador progresivo en KPIs
- Aparición escalonada de tarjetas (`slideUp`)
- Asignación escalonada de filas de tabla
- Auto-dismiss de mensajes después de 4s
- Hover elevación en tarjetas
- Focus glow en inputs
- Transiciones suaves entre modo claro/oscuro

## Estructura del proyecto

```
sales_a2/
├── billing/
│   ├── admin.py           — Registro de modelos en admin (incluye inlines)
│   ├── apps.py
│   ├── forms.py           — Todos los formularios y formsets
│   ├── mixins.py          — ExportListMixin (PDF/Excel genérico)
│   ├── models.py          — 10 modelos del negocio
│   ├── urls.py            — Rutas de la app (8 secciones)
│   ├── views.py           — Vistas (CBV + FBV)
│   ├── management/commands/ — seed_products, seed_customers
│   ├── migrations/        — 6 migraciones (incluye datos semilla)
│   └── templates/billing/ — 20+ templates con diseño por secciones
├── config/
│   ├── settings.py        — Configuración de Django
│   ├── urls.py            — Rutas raíz
│   ├── wsgi.py
│   └── asgi.py
├── shared/
│   ├── validators.py      — Validación de cédula ecuatoriana (módulo 10)
│   ├── mixins.py          — StaffRequiredMixin
│   └── decorators.py      — audit_action (auditoría en consola)
├── templates/
│   └── registration/      — login.html, signup.html
├── static/
├── manage.py
└── requirements.txt
```

## Instalación y ejecución

```bash
# Crear y activar entorno virtual
python -m venv venv
.\venv\Scripts\activate

# Instalar dependencias
python -m pip install -r requirements.txt

# Ejecutar migraciones
python manage.py migrate

# (Opcional) Sembrar datos iniciales
python manage.py seed_products
python manage.py seed_customers

# Iniciar servidor
python manage.py runserver
```

Accede a `http://localhost:8000/`.

## Dependencias

| Paquete      | Uso                   |
|--------------|-----------------------|
| `Django`     | Framework web         |
| `openpyxl`   | Exportación a `.xlsx` |
| `reportlab`  | Exportación a PDF     |
| `pillow`     | Manejo de imágenes    |

## Uso del mixin de exportación en otros listados

```python
# 1) En la vista
class MiListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = MiModelo
    export_title = 'Listado de Ejemplo'
    export_fields = ['campo1', 'campo2.relacion']  # opcional
    export_headers = ['Encabezado 1', 'Encabezado 2']  # opcional
```

```django
{# 2) En su plantilla #}
{% include 'billing/_export_buttons.html' %}
```

Si no se define `export_fields`, exporta todos los campos del modelo.
