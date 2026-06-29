from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'name',
            'description',
            'brand',
            'group',
            'suppliers',
            'unit_price',
            'stock',
            'image',
            'is_active',
        ]

        labels = {
            'name': 'Nombre del Producto',
            'description': 'Descripción',
            'brand': 'Marca',
            'group': 'Grupo / Categoría',
            'suppliers': 'Proveedores',
            'unit_price': 'Precio Unitario ($)',
            'stock': 'Stock',
            'image': 'Imagen',
            'is_active': 'Producto Activo',
        }

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Laptop HP Pavilion',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Describa las características del producto...',
            }),
            'brand': forms.Select(attrs={
                'class': 'form-select',
            }),
            'group': forms.Select(attrs={
                'class': 'form-select',
            }),
            'suppliers': forms.SelectMultiple(attrs={
                'class': 'form-select',
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0.01',
                'placeholder': '0.00',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'placeholder': '0',
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }

        help_texts = {
            'name': 'Ingrese un nombre claro para identificar el producto.',
            'description': 'Descripción opcional para mostrar información adicional.',
            'brand': 'Seleccione la marca del producto.',
            'group': 'Seleccione la categoría o grupo del producto.',
            'suppliers': 'Mantenga presionado Ctrl (Cmd en Mac) para seleccionar varios.',
            'unit_price': 'El precio debe ser mayor que cero.',
            'stock': 'Cantidad disponible en inventario.',
            'image': 'Formatos recomendados: JPG, PNG o WEBP.',
        }

        error_messages = {
            'name': {
                'required': 'El nombre del producto es obligatorio.',
            },
            'brand': {
                'required': 'Debe seleccionar una marca.',
            },
            'group': {
                'required': 'Debe seleccionar un grupo.',
            },
            'unit_price': {
                'required': 'El precio unitario es obligatorio.',
                'invalid': 'Ingrese un precio unitario válido.',
            },
            'stock': {
                'required': 'El stock es obligatorio.',
                'invalid': 'Ingrese una cantidad válida para el stock.',
            },
        }

    def clean_unit_price(self):
        unit_price = self.cleaned_data.get('unit_price')

        if unit_price is None or unit_price <= 0:
            raise forms.ValidationError(
                'El precio unitario debe ser mayor que cero.'
            )

        return unit_price

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')

        if stock is None or stock < 0:
            raise forms.ValidationError(
                'El stock no puede ser negativo.'
            )

        return stock
