
from django.core.management.base import BaseCommand
from django.db import transaction
from tienda.models import (
    Cliente, Categoria, MetodoPago, Sucursal,
    Producto, Inventario, Empleado, Pedido, DetallePedido
)
from faker import Faker
import random


class Command(BaseCommand):

    @transaction.atomic
    def handle(self, *args, **options):

        fake = Faker('es_CL')

        # 1. CLIENTES
        self.stdout.write('Generando clientes...')

        for _ in range(1000):
            while True:
                rut = str(random.randint(10000000, 25000000))
                if not Cliente.objects.filter(rut=rut).exists():
                    break

            while True:
                correo = fake.unique.email()
                if not Cliente.objects.filter(correo=correo).exists():
                    break

            Cliente.objects.create(
                rut=rut,
                nombre=fake.name(),
                correo=correo,
                telefono=fake.numerify(text='+569########'),
                direccion=fake.address()
            )

        # 2. CATEGORÍAS
        self.stdout.write('Generando categorías...')

        nombres_categorias = [
            'Guitarras y Bajos',
            'Teclados y Pianos',
            'Baterías y Percusión',
            'Audio Profesional',
            'Accesorios y Otros'
        ]

        categorias = []

        for nombre in nombres_categorias:
            categoria, _ = Categoria.objects.get_or_create(
                nombre=nombre
            )
            categorias.append(categoria)

        # 3. SUCURSALES
        self.stdout.write('Generando sucursales...')

        datos_sucursales = [
            (
                'Sucursal Santiago Centro',
                "Av. Libertador Bernardo O'Higgins 1234, Santiago"
            ),
            (
                'Sucursal Providencia',
                'Av. Providencia 5678, Providencia'
            ),
            (
                'Sucursal Las Condes',
                'Av. Las Condes 9101, Las Condes'
            )
        ]

        sucursales = []

        for nombre, direccion in datos_sucursales:
            sucursal, _ = Sucursal.objects.get_or_create(
                nombre=nombre,
                defaults={'direccion': direccion}
            )
            sucursales.append(sucursal)

        # 4. MÉTODOS DE PAGO
        self.stdout.write('Generando métodos de pago...')

        for codigo, descripcion in MetodoPago.METODOS_PERMITIDOS:
            MetodoPago.objects.get_or_create(nombre=codigo)

        # 5. PRODUCTOS
        self.stdout.write('Generando productos...')

        instrumentos = [
            ('Guitarra Eléctrica Stratocaster', 'Fender', 450000, 0),
            ('Guitarra Acústica F310', 'Yamaha', 180000, 0),
            ('Bajo Eléctrico Jazz Bass', 'Fender', 650000, 0),
            ('Guitarra Clásica C40', 'Yamaha', 150000, 0),
            ('Teclado PSR-E383', 'Yamaha', 250000, 1),
            ('Piano Digital P-145', 'Yamaha', 650000, 1),
            ('Sintetizador Minilogue', 'Korg', 550000, 1),
            ('Teclado CT-S300', 'Casio', 200000, 1),
            ('Batería Acústica Export', 'Pearl', 900000, 2),
            ('Batería Electrónica TD-02K', 'Roland', 650000, 2),
            ('Cajón Peruano', 'Meinl', 120000, 2),
            ('Platillo Crash 16', 'Zildjian', 180000, 2),
            ('Micrófono SM58', 'Shure', 140000, 3),
            ('Interfaz Scarlett Solo', 'Focusrite', 180000, 3),
            ('Monitor de Estudio HS5', 'Yamaha', 300000, 3),
            ('Consola de Audio Xenyx', 'Behringer', 220000, 3),
            ('Cuerdas para Guitarra', 'DAddario', 15000, 4),
            ('Afinador Cromático', 'Boss', 35000, 4),
            ('Cable de Instrumento 3m', 'Planet Waves', 25000, 4),
            ('Soporte para Guitarra', 'Hercules', 45000, 4),
        ]

        productos = []

        for numero, (nombre, marca, precio, indice) in enumerate(
            instrumentos, start=1
        ):
            producto, _ = Producto.objects.get_or_create(
                sku=f'MP-{numero:05d}',
                defaults={
                    'nombre': nombre,
                    'marca': marca,
                    'descripcion': f'{nombre} marca {marca}',
                    'precio': precio,
                    'categoria': categorias[indice]
                }
            )
            productos.append(producto)

        # 6. INVENTARIO INICIAL
        self.stdout.write('Creando inventario inicial...')

        for producto in productos:
            for sucursal in sucursales:
                Inventario.objects.get_or_create(
                    producto=producto,
                    sucursal=sucursal,
                    defaults={'cantidad': random.randint(10, 50)}
                )

        # 7. EMPLEADOS
        self.stdout.write('Generando empleados...')

        distribucion = [34, 33, 33]

        cargos = [
            'Vendedor',
            'Cajero',
            'Encargado de Bodega',
            'Supervisor',
            'Atención al Cliente'
        ]

        for sucursal, cantidad in zip(sucursales, distribucion):
            for _ in range(cantidad):

                while True:
                    correo = fake.unique.email()
                    if not Empleado.objects.filter(correo=correo).exists():
                        break

                Empleado.objects.create(
                    nombre=fake.name(),
                    correo=correo,
                    cargo=random.choice(cargos),
                    sucursal=sucursal,
                    sueldo=random.randint(550000, 1200000)
                )

        # 8. PEDIDOS
        self.stdout.write('Generando 200 pedidos...')

        clientes = list(Cliente.objects.all())
        metodos_pago = list(MetodoPago.objects.all())

        estados = [
            'pendiente',
            'pagado',
            'enviado',
            'entregado'
        ]

        for _ in range(200):

            cliente = random.choice(clientes)
            sucursal = random.choice(sucursales)
            metodo_pago = random.choice(metodos_pago)

            pedido = Pedido.objects.create(
                cliente=cliente,
                sucursal=sucursal,
                metodo_pago=metodo_pago,
                direccion_entrega=cliente.direccion,
                estado=random.choice(estados),
                total=0
            )

            cantidad_productos = random.randint(1, 3)
            seleccionados = random.sample(
                productos,
                cantidad_productos
            )

            total = 0

            for producto in seleccionados:
                cantidad = random.randint(1, 3)

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=producto.precio
                )

                total += producto.precio * cantidad

            pedido.total = total
            pedido.save(update_fields=['total'])

        self.stdout.write(
            self.style.SUCCESS(
                '¡Datos generados correctamente en MySQL!'
            )
        )
