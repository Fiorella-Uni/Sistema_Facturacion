from django.core.management.base import BaseCommand
from billing.models import Customer, CustomerProfile


def make_valid_cedula(base):
    """Genera una cédula ecuatoriana válida a partir de 9 dígitos."""
    coeffs = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    digits = [int(d) for d in str(base).zfill(9)]
    total = 0
    for i in range(9):
        r = digits[i] * coeffs[i]
        if r >= 10:
            r -= 9
        total += r
    verifier = (10 - (total % 10)) % 10
    return f'{base}{verifier}'


class Command(BaseCommand):
    help = 'Crea hasta 5 clientes de ejemplo'

    def handle(self, *args, **options):
        existing = Customer.objects.count()
        needed = max(0, 5 - existing)
        if needed == 0:
            self.stdout.write(self.style.WARNING(f'Ya hay {existing} clientes (máximo 5)'))
            return

        bases = [171003406, 172345678, 171234567, 170123456, 171234561]
        sample_customers = [
            ('Ana María', 'López García', 'ana@email.com', '0999123401'),
            ('Carlos', 'Mendoza Ruiz', 'carlos@email.com', '0999123402'),
            ('María', 'Fernández Vega', 'maria@email.com', '0999123403'),
            ('Pedro', 'Gómez Castillo', 'pedro@email.com', '0999123404'),
            ('Lucía', 'Paredes Silva', 'lucia@email.com', '0999123405'),
        ]

        created = 0
        for i in range(needed):
            first, last, email, phone = sample_customers[existing + i]
            dni = make_valid_cedula(bases[existing + i])

            if Customer.objects.filter(dni=dni).exists():
                self.stdout.write(f'  Cliente con DNI {dni} ya existe, saltando')
                continue

            customer = Customer.objects.create(
                dni=dni,
                first_name=first,
                last_name=last,
                email=email,
                phone=phone,
                is_active=True,
            )
            CustomerProfile.objects.get_or_create(customer=customer)
            created += 1
            self.stdout.write(f'  Creado: {customer.full_name} ({dni})')

        total = Customer.objects.count()
        self.stdout.write(self.style.SUCCESS(f'{created} cliente(s) creado(s). Total: {total}'))
