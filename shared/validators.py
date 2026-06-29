from django.core.exceptions import ValidationError


def validate_cedula_ec(value):
    """Valida cedula ecuatoriana basica o RUC de 13 digitos."""
    if not value.isdigit():
        raise ValidationError('El DNI/RUC debe contener solo números.')

    if len(value) not in [10, 13]:
        raise ValidationError('El DNI/RUC debe tener 10 o 13 dígitos.')

    cedula = value[:10]

    province = int(cedula[:2])

    if province < 1 or province > 24:
        raise ValidationError('Código de provincia inválido.')

    if int(cedula[2]) > 6:
        raise ValidationError('Tercer dígito inválido (debe ser ≤ 6).')

    digits = [int(d) for d in cedula]
    coefficients = [2, 1, 2, 1, 2, 1, 2, 1, 2]
    total = 0

    for i in range(9):
        result = digits[i] * coefficients[i]
        if result >= 10:
            result -= 9
        total += result

    verifier = 10 - (total % 10)
    if verifier == 10:
        verifier = 0

    if verifier != digits[9]:
        raise ValidationError('Número de cédula inválido.')