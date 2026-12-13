# MusicPro - Evaluación 2

Aplicación web desarrollada con Django para la gestión de la tienda de instrumentos musicales MusicPro. Incluye catálogo de productos, carrito de compras, sucursales y paneles de administración y bodega.

## Requisitos

- Python 3.14
- `pip`

## Instalación y ejecución

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configura una clave de Django para el entorno local. Puedes generar una con:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copia el valor generado y expórtalo antes de iniciar la aplicación:

```bash
export DJANGO_SECRET_KEY="pega-aqui-la-clave-generada"
```

Luego prepara la base de datos e inicia el servidor:

```bash
python manage.py migrate
python manage.py runserver
```

La aplicación estará disponible en `http://127.0.0.1:8000/`. Para acceder al panel de administración en `/admin/`, crea un superusuario:

```bash
python manage.py createsuperuser
```
Usar django  desde la terminal 
1. para que Django encuentre MySQL
export DYLD_LIBRARY_PATH="/usr/local/mysql/lib:${DYLD_LIBRARY_PATH:-}"

2. para que Django se conecte a la base de datos 
read -rs "MUSICPRO_DB_PASSWORD?Contraseña de MySQL: "
export MUSICPRO_DB_PASSWORD

3. para activar el servidor
./venv/bin/python3.14 manage.py runserver

## Conexión y desconexión manual de MYSQL

- iniciar mysql
sudo /usr/local/mysql/support-files/mysql.server start

- detener mysql
sudo /usr/local/mysql/support-files/mysql.server stop


La base de datos SQLite y la clave secreta local no se incluyen en el repositorio. Define `DJANGO_SECRET_KEY` también en cualquier entorno desplegado; el valor de desarrollo predeterminado de la configuración no es seguro para producción.

## API RESTful (Evaluación 4)

Se agregó Django REST Framework con autenticación JWT (SimpleJWT) y CORS para React.

### Instalación

```bash
pip install -r requirements.txt
python manage.py migrate        # crea también el grupo "sistema_bodega"
python manage.py runserver
```

### API interna `/api/v0/` (la usa el frontend React)

| Método | Endpoint | Propósito |
|---|---|---|
| POST | `/api/v0/auth/login/` | Iniciar sesión y obtener JWT |
| POST | `/api/v0/auth/refresh/` | Renovar el access token |
| GET | `/api/v0/auth/me/` | Usuario autenticado |
| GET / POST | `/api/v0/productos/` | Listar / crear productos |
| GET / PUT / PATCH / DELETE | `/api/v0/productos/<id>/` | Consultar / modificar / eliminar |
| GET | `/api/v0/categorias/` | Categorías para el formulario |
| GET | `/api/v0/bodega/productos/` | Catálogo de Bodega (consumido desde /api/v1/ del compañero) |
| GET | `/api/v0/bodega/stock/?sku=` | Stock en Bodega vs. stock local |
| POST | `/api/v0/bodega/solicitudes/` | Pedir reposición a Bodega |

Cualquier usuario autenticado puede consultar; crear, modificar, eliminar y pedir reposición requiere `is_staff` (si no, 403).

### API externa `/api/v1/` (rol Proveedor, para el sistema Bodega)

| Método | Endpoint | Propósito |
|---|---|---|
| POST | `/api/v1/auth/login/` | JWT para la cuenta de integración |
| GET | `/api/v1/productos/stock-critico/?sucursal=<id>` | Productos con stock ≤ 5 |
| GET | `/api/v1/productos/disponibilidad/?sku=<sku>` | Stock del producto por sucursal |
| POST | `/api/v1/avisos-despacho/` | Bodega informa un despacho y se suma al inventario |

Para que el compañero los consuma: crear un usuario en `/admin/` y agregarlo al grupo **sistema_bodega**. Otros usuarios reciben 403.

### Rol Cliente (consumo de la API de Bodega)

El código está en `tienda/api_v1/cliente.py` y usa las variables de entorno:

```bash
export BODEGA_API_URL="http://IP-DEL-COMPAÑERO:8000"
export BODEGA_API_USER="usuario-que-entrega-el-compañero"
export BODEGA_API_PASSWORD="clave-que-entrega-el-compañero"
export MUSICPRO_SUCURSAL_ID=1      # sucursal de MusicPro que pide reposición
```

Servicios consumidos: `GET /api/v1/productos/`, `GET /api/v1/productos/stock/?sku=` y `POST /api/v1/solicitudes-productos/`.

### Frontend React

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
```

Si Django no está en `http://127.0.0.1:8000`, crear `frontend/.env` con `VITE_API_URL=http://HOST:PUERTO/api/v0`.

La documentación de endpoints, el flujo de integración, las evidencias de pruebas y el registro de uso de IA están en `documentacion_api.xlsx` (y el registro de IA también en `REGISTRO_USO_IA.md`).
