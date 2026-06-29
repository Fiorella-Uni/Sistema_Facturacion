from django.db import migrations


def seed_initial_data(apps, schema_editor):
    Brand = apps.get_model('billing', 'Brand')
    ProductGroup = apps.get_model('billing', 'ProductGroup')
    Supplier = apps.get_model('billing', 'Supplier')

    brands = [
        ('Samsung', 'Electrónica de consumo y electrodomésticos'),
        ('Sony', 'Audio, video y entretenimiento'),
        ('Nike', 'Calzado, ropa y accesorios deportivos'),
    ]
    for name, desc in brands:
        Brand.objects.get_or_create(name=name, defaults={'description': desc, 'is_active': True})

    groups = [
        ('Electrónicos',),
        ('Ropa y Accesorios',),
        ('Alimentos y Bebidas',),
    ]
    for (name,) in groups:
        ProductGroup.objects.get_or_create(name=name, defaults={'is_active': True})

    suppliers = [
        ('Distribuidora del Pacífico', 'Carlos Mendoza', 'carlos@distpacifico.com', '0999123456'),
        ('Importadora Andina S.A.', 'María Fernanda Ruiz', 'mruiz@importadora-andina.com', '0999234567'),
        ('Mayorista Nacional', 'José Luis Gómez', 'ventas@mayoristanacional.com', '0999345678'),
    ]
    for name, contact, email, phone in suppliers:
        Supplier.objects.get_or_create(
            name=name,
            defaults={
                'contact_name': contact,
                'email': email,
                'phone': phone,
                'is_active': True,
            }
        )


def reverse_seed(apps, schema_editor):
    Brand = apps.get_model('billing', 'Brand')
    ProductGroup = apps.get_model('billing', 'ProductGroup')
    Supplier = apps.get_model('billing', 'Supplier')

    for name in ['Samsung', 'Sony', 'Nike']:
        Brand.objects.filter(name=name).delete()
    for name in ['Electrónicos', 'Ropa y Accesorios', 'Alimentos y Bebidas']:
        ProductGroup.objects.filter(name=name).delete()
    for name in ['Distribuidora del Pacífico', 'Importadora Andina S.A.', 'Mayorista Nacional']:
        Supplier.objects.filter(name=name).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('billing', '0003_product_image'),
    ]

    operations = [
        migrations.RunPython(seed_initial_data, reverse_seed),
    ]
