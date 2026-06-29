from django.core.management.base import BaseCommand
from billing.models import Brand, ProductGroup, Supplier, Product


class Command(BaseCommand):
    help = 'Crea hasta 5 productos de ejemplo'

    def handle(self, *args, **options):
        brands = list(Brand.objects.all())
        groups = list(ProductGroup.objects.all())
        suppliers = list(Supplier.objects.all())

        if not brands or not groups:
            self.stdout.write(self.style.ERROR('Se necesitan marcas y grupos primero'))
            return

        existing = Product.objects.count()
        needed = max(0, 5 - existing)
        if needed == 0:
            self.stdout.write(self.style.WARNING(f'Ya hay {existing} productos (máximo 5)'))
            return

        sample_products = [
            ('Laptop HP Pavilion 15', 'Core i5, 16GB RAM, 512GB SSD', 1200.00, 10),
            ('Smart TV Samsung 55"', '4K UHD, Smart TV, HDR', 850.00, 8),
            ('Auriculares Sony WH-1000XM5', 'Cancelación de ruido, inalámbricos', 350.00, 15),
            ('Zapatillas Nike Air Max', 'Running, talla 42, color negro', 120.00, 25),
            ('Tablet Samsung Galaxy Tab S9', '11", 256GB, WiFi', 650.00, 12),
        ]

        created = 0
        for i in range(needed):
            name, desc, price, stock = sample_products[existing + i]
            brand = brands[(existing + i) % len(brands)]
            group = groups[(existing + i) % len(groups)]

            product = Product.objects.create(
                name=name,
                description=desc,
                brand=brand,
                group=group,
                unit_price=price,
                stock=stock,
                is_active=True,
            )
            if suppliers:
                product.suppliers.set(suppliers[:min(3, len(suppliers))])
            created += 1
            self.stdout.write(f'  Creado: {product.name}')

        total = Product.objects.count()
        self.stdout.write(self.style.SUCCESS(f'{created} producto(s) creado(s). Total: {total}'))
