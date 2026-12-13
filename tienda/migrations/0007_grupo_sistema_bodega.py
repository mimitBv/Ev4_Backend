from django.db import migrations


def crear_grupo(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.get_or_create(name='sistema_bodega')


def eliminar_grupo(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name='sistema_bodega').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('tienda', '0006_pedido_direccion_entrega'),
    ]

    operations = [
        migrations.RunPython(crear_grupo, eliminar_grupo),
    ]
