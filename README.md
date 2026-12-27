# Gestor de Stock

Aplicación web para controlar el inventario de un comercio (pensada para una farmacia o almacén), con alertas de **productos vencidos**, **próximos a vencer** y **stock bajo**.

![Captura de la aplicación](docs/screenshot.png)

## Funcionalidades

- Alta, edición y baja de productos (CRUD completo).
- Estado automático de cada producto:
  - **Vencido**: la fecha de vencimiento ya pasó.
  - **Por vencer**: vence en los próximos 30 días (configurable con `ALERT_DAYS`).
  - **Stock bajo**: la cantidad es igual o menor al stock mínimo.
- Tarjetas de resumen que también funcionan como filtro.
- Búsqueda por nombre o categoría.
- Validación de datos en el servidor con mensajes de error claros.
- API REST en JSON, usada por el frontend con `fetch`.

## Tecnologías

- **Backend:** Python 3, Flask
- **Base de datos:** SQLite
- **Frontend:** HTML, CSS y JavaScript (sin frameworks)
- **Tests:** pytest

## Cómo ejecutarlo

```bash
git clone https://github.com/mircotech4-pixel/gestor-de-stock.git
cd gestor-de-stock
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt

flask --app app seed            # Carga productos de ejemplo (opcional)
flask --app app run
```

Después abrí http://127.0.0.1:5000 en el navegador.

## Tests

```bash
pytest
```

## API

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/products?q=&status=` | Lista productos (búsqueda y filtro por estado opcionales) |
| GET | `/api/products/<id>` | Devuelve un producto |
| POST | `/api/products` | Crea un producto |
| PUT | `/api/products/<id>` | Modifica un producto |
| DELETE | `/api/products/<id>` | Borra un producto |
| GET | `/api/summary` | Cantidad de productos por estado |

Ejemplo de alta:

```bash
curl -X POST http://127.0.0.1:5000/api/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Ibuprofeno 400mg", "category": "Medicamentos", "quantity": 40, "min_stock": 10, "expiry_date": "2027-03-15"}'
```

## Estructura

```
app/
  __init__.py      # Crea la app Flask
  db.py            # Conexión a SQLite, esquema y comando seed
  routes.py        # Página principal y API REST
  templates/       # HTML
  static/          # CSS y JavaScript
tests/             # Tests con pytest
```

## Autor

Mirco Rodriguez — estudiante de Desarrollo de Aplicaciones (IUA), Córdoba, Argentina.
