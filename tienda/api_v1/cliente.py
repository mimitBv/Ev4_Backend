"""Rol Cliente /api/v1/: MusicPro (Sucursal) consume los servicios del sistema Bodega.

Cada llamada usa un JWT Bearer obtenido con la cuenta de integración que
entrega el compañero (variables BODEGA_API_USER y BODEGA_API_PASSWORD).
"""
import requests
from django.conf import settings

_token = None


class ErrorBodega(Exception):
    def __init__(self, mensaje, status=None):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.status = status


def _url(ruta):
    return settings.BODEGA_API_URL.rstrip('/') + ruta


def _obtener_token():
    global _token
    try:
        r = requests.post(
            _url(settings.BODEGA_API_LOGIN),
            json={'username': settings.BODEGA_API_USER, 'password': settings.BODEGA_API_PASSWORD},
            timeout=settings.BODEGA_API_TIMEOUT,
        )
    except requests.RequestException:
        raise ErrorBodega('No fue posible conectar con el sistema Bodega.')
    if r.status_code != 200:
        raise ErrorBodega('Bodega rechazó las credenciales de integración.', r.status_code)
    _token = r.json().get('access')
    return _token


def _solicitar(metodo, ruta, **kwargs):
    """Envía la solicitud con JWT Bearer. Si el token venció (401) lo renueva una vez."""
    global _token
    for intento in range(2):
        token = _token or _obtener_token()
        try:
            r = requests.request(
                metodo, _url(ruta),
                headers={'Authorization': f'Bearer {token}'},
                timeout=settings.BODEGA_API_TIMEOUT,
                **kwargs,
            )
        except requests.RequestException:
            raise ErrorBodega('No fue posible conectar con el sistema Bodega.')
        if r.status_code == 401 and intento == 0:
            _token = None
            continue
        break

    if r.status_code == 401:
        raise ErrorBodega('Bodega respondió 401: token JWT inválido o vencido.', 401)
    if r.status_code == 403:
        raise ErrorBodega('Bodega respondió 403: la cuenta de integración no tiene permisos.', 403)
    try:
        datos = r.json()
    except ValueError:
        raise ErrorBodega(f'Bodega respondió {r.status_code} sin JSON válido.', r.status_code)
    if r.status_code >= 400:
        raise ErrorBodega(datos, r.status_code)
    return datos


# --- Servicios de Bodega consumidos por MusicPro ---

def listar_productos():
    """GET /api/v1/productos/ : catálogo de productos disponibles para abastecimiento."""
    return _solicitar('GET', '/api/v1/productos/')


def consultar_stock(sku):
    """GET /api/v1/productos/stock/?sku= : stock disponible en Bodega de un producto."""
    return _solicitar('GET', '/api/v1/productos/stock/', params={'sku': sku})


def crear_solicitud(sucursal, sku, cantidad):
    """POST /api/v1/solicitudes-productos/ : pide reposición de un producto a Bodega."""
    return _solicitar('POST', '/api/v1/solicitudes-productos/', json={
        'sucursal_id': sucursal.id_sucursal,
        'sucursal': sucursal.nombre,
        'sku': sku,
        'cantidad': cantidad,
    })
