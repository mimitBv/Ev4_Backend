"""API interna /api/v0/: la consume el frontend React de MusicPro."""
from django.conf import settings
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..api_v1 import cliente as bodega
from ..models import Categoria, Inventario, Producto, Sucursal
from ..permissions import EsStaffOSoloLectura
from ..serializers import CategoriaSerializer, ProductoSerializer, SolicitudBodegaSerializer


class ProductoViewSet(viewsets.ModelViewSet):
    """CRUD de productos: GET, POST, PUT, PATCH y DELETE en /api/v0/productos/."""
    queryset = Producto.objects.select_related('categoria').order_by('id_producto')
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticated, EsStaffOSoloLectura]


class CategoriaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Categoria.objects.order_by('nombre')
    serializer_class = CategoriaSerializer


@api_view(['GET'])
def me(request):
    """GET /api/v0/auth/me/ : datos del usuario autenticado con el JWT."""
    u = request.user
    return Response({
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'is_staff': u.is_staff,
    })


# --- Uso de los servicios de Bodega (rol Cliente /api/v1/) ---

def _error_bodega(e):
    # 401/403 de Bodega se informan como 502: el fallo es del sistema externo,
    # no de la sesión del usuario de React.
    return Response({'detail': e.mensaje, 'status_bodega': e.status},
                    status=status.HTTP_502_BAD_GATEWAY)


@api_view(['GET'])
def bodega_productos(request):
    """Catálogo de Bodega marcando qué productos ya existen en MusicPro."""
    try:
        datos = bodega.listar_productos()
    except bodega.ErrorBodega as e:
        return _error_bodega(e)
    productos = datos.get('results', datos) if isinstance(datos, dict) else datos
    skus_locales = set(Producto.objects.values_list('sku', flat=True))
    for p in productos:
        if isinstance(p, dict):
            p['existe_en_musicpro'] = p.get('sku') in skus_locales
    return Response(productos)


@api_view(['GET'])
def bodega_stock(request):
    """Compara el stock de Bodega con el stock local de la sucursal."""
    sku = request.query_params.get('sku')
    if not sku:
        return Response({'detail': 'Debe indicar el parámetro sku.'},
                        status=status.HTTP_400_BAD_REQUEST)
    try:
        datos = bodega.consultar_stock(sku)
    except bodega.ErrorBodega as e:
        return _error_bodega(e)
    local = Inventario.objects.filter(
        producto__sku=sku, sucursal_id=settings.MUSICPRO_SUCURSAL_ID
    ).values_list('cantidad', flat=True).first()
    return Response({'sku': sku, 'stock_local': local or 0, 'bodega': datos})


@api_view(['POST'])
def bodega_solicitar(request):
    """Envía a Bodega una solicitud de reposición para la sucursal de MusicPro."""
    if not request.user.is_staff:
        return Response({'detail': 'Solo el personal puede solicitar reposición.'},
                        status=status.HTTP_403_FORBIDDEN)
    serializer = SolicitudBodegaSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    sucursal = Sucursal.objects.filter(id_sucursal=settings.MUSICPRO_SUCURSAL_ID).first()
    if sucursal is None:
        return Response({'detail': 'La sucursal configurada no existe.'},
                        status=status.HTTP_404_NOT_FOUND)
    try:
        datos = bodega.crear_solicitud(sucursal, **serializer.validated_data)
    except bodega.ErrorBodega as e:
        return _error_bodega(e)
    return Response(datos, status=status.HTTP_201_CREATED)
