from rest_framework import serializers

from .models import Categoria, Inventario, Producto


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id_categoria', 'nombre']


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = Producto
        fields = [
            'id_producto', 'sku', 'nombre', 'marca', 'descripcion',
            'precio', 'categoria', 'categoria_nombre',
        ]

    def validate_sku(self, value):
        # Un SKU vacío se guarda como NULL para no chocar con la restricción unique.
        return value or None

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a 0.')
        return value


class InventarioSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(source='producto.sku', read_only=True)
    producto = serializers.CharField(source='producto.nombre', read_only=True)
    sucursal_id = serializers.IntegerField(source='sucursal.id_sucursal', read_only=True)
    sucursal = serializers.CharField(source='sucursal.nombre', read_only=True)

    class Meta:
        model = Inventario
        fields = ['id_inventario', 'sku', 'producto', 'sucursal_id', 'sucursal', 'cantidad']


class AvisoDespachoSerializer(serializers.Serializer):
    """JSON que envía Bodega al despachar productos a una sucursal de MusicPro."""
    sku = serializers.CharField(max_length=50)
    sucursal_id = serializers.IntegerField()
    cantidad = serializers.IntegerField(min_value=1)
    guia_despacho = serializers.CharField(max_length=50, required=False, allow_blank=True)

    def validate_sku(self, value):
        try:
            return Producto.objects.get(sku=value)
        except Producto.DoesNotExist:
            raise serializers.ValidationError('No existe un producto con ese SKU.')

    def validate_sucursal_id(self, value):
        from .models import Sucursal
        try:
            return Sucursal.objects.get(id_sucursal=value)
        except Sucursal.DoesNotExist:
            raise serializers.ValidationError('No existe una sucursal con ese ID.')


class SolicitudBodegaSerializer(serializers.Serializer):
    """Datos que React envía para pedir reposición a Bodega."""
    sku = serializers.CharField(max_length=50)
    cantidad = serializers.IntegerField(min_value=1)

    def validate_sku(self, value):
        if not Producto.objects.filter(sku=value).exists():
            raise serializers.ValidationError('El SKU no existe en MusicPro.')
        return value
