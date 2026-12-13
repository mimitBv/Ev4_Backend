"""Rol Proveedor /api/v1/: servicios que MusicPro (Sucursal) publica para Bodega."""
from django.conf import settings
from django.db import transaction
from django.db.models import F, Sum
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..models import Inventario, Producto
from ..permissions import EsSistemaBodega
from ..serializers import AvisoDespachoSerializer, InventarioSerializer

PERMISOS = [IsAuthenticated, EsSistemaBodega]


@api_view(['GET'])
@permission_classes(PERMISOS)
def stock_critico(request):
    """GET /api/v1/productos/stock-critico/?sucursal=<id>
    Productos que necesitan reposición urgente (cantidad <= STOCK_CRITICO)."""
    inventario = Inventario.objects.select_related('producto', 'sucursal').filter(
        cantidad__lte=settings.STOCK_CRITICO
    ).order_by('cantidad')
    sucursal = request.query_params.get('sucursal')
    if sucursal:
        if not sucursal.isdigit():
            return Response({'detail': 'El parámetro sucursal debe ser numérico.'},
                            status=status.HTTP_400_BAD_REQUEST)
        inventario = inventario.filter(sucursal_id=sucursal)
    return Response({
        'umbral': settings.STOCK_CRITICO,
        'total': inventario.count(),
        'productos': InventarioSerializer(inventario, many=True).data,
    })


@api_view(['GET'])
@permission_classes(PERMISOS)
def disponibilidad(request):
    """GET /api/v1/productos/disponibilidad/?sku=<sku>
    Stock disponible de un producto en cada sucursal de MusicPro."""
    sku = request.query_params.get('sku')
    if not sku:
        return Response({'detail': 'Debe indicar el parámetro sku.'},
                        status=status.HTTP_400_BAD_REQUEST)
    try:
        producto = Producto.objects.get(sku=sku)
    except Producto.DoesNotExist:
        return Response({'detail': f'No existe un producto con SKU {sku}.'},
                        status=status.HTTP_404_NOT_FOUND)
    inventario = producto.inventarios.select_related('sucursal')
    return Response({
        'sku': producto.sku,
        'producto': producto.nombre,
        'stock_total': inventario.aggregate(total=Sum('cantidad'))['total'] or 0,
        'sucursales': InventarioSerializer(inventario, many=True).data,
    })


@api_view(['POST'])
@permission_classes(PERMISOS)
def avisos_despacho(request):
    """POST /api/v1/avisos-despacho/
    Bodega informa productos despachados a una sucursal; se suman al inventario."""
    serializer = AvisoDespachoSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    datos = serializer.validated_data
    producto, sucursal = datos['sku'], datos['sucursal_id']

    with transaction.atomic():
        inventario, _ = Inventario.objects.get_or_create(producto=producto, sucursal=sucursal)
        Inventario.objects.filter(pk=inventario.pk).update(cantidad=F('cantidad') + datos['cantidad'])
        inventario.refresh_from_db()

    return Response({
        'id_inventario': inventario.id_inventario,
        'sku': producto.sku,
        'sucursal_id': sucursal.id_sucursal,
        'guia_despacho': datos.get('guia_despacho', ''),
        'cantidad_recibida': datos['cantidad'],
        'stock_actual': inventario.cantidad,
        'mensaje': 'Aviso de despacho registrado e inventario actualizado.',
    }, status=status.HTTP_201_CREATED)
