from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Brand, ProductGroup, Supplier, Customer

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class':'form-control'}))
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    class Meta:
        model = User
        fields = ['username','first_name','last_name','email','password1','password2']
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields: self.fields[f].widget.attrs['class'] = 'form-control'

class BrandForm(forms.ModelForm):
    class Meta:
        model = Brand
        fields = ['name', 'description', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'is_active': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }


class ProductGroupForm(forms.ModelForm):
    class Meta:
        model = ProductGroup
        fields = ['name', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ['name', 'contact_name', 'email', 'phone', 'address', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'contact_name': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
            'phone': forms.TextInput(attrs={'class':'form-control'}),
            'address': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'is_active': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['dni', 'first_name', 'last_name', 'email', 'phone', 'address', 'is_active']
        widgets = {
            'dni': forms.TextInput(attrs={'class':'form-control'}),
            'first_name': forms.TextInput(attrs={'class':'form-control'}),
            'last_name': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
            'phone': forms.TextInput(attrs={'class':'form-control'}),
            'address': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'is_active': forms.CheckboxInput(attrs={'class':'form-check-input'}),
        }



class ProductFilterForm(forms.Form):
    """Filtros de búsqueda del listado de productos.

    Cada columna de la consulta tiene su control según el tipo de dato:
      - Texto  -> input de texto (búsqueda parcial)
      - FK/M2M -> select desplegable
      - Numérico (precio/stock) -> rango min/max con inputs numéricos
      - Booleano (estado) -> select Todos/Activo/Inactivo
    Todos los campos son opcionales (required=False) porque son filtros.
    """
    ACTIVE_CHOICES = [('', 'Todos'), ('1', 'Activo'), ('0', 'Inactivo')]

    name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Buscar nombre...'}),
    )
    description = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Buscar descripción...'}),
    )
    brand = forms.ModelChoiceField(
        queryset=Brand.objects.filter(is_active=True), required=False, empty_label='Todas las marcas',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    group = forms.ModelChoiceField(
        queryset=ProductGroup.objects.filter(is_active=True), required=False, empty_label='Todos los grupos',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    supplier = forms.ModelChoiceField(
        queryset=Supplier.objects.filter(is_active=True), required=False, empty_label='Todos los proveedores',
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    price_min = forms.DecimalField(
        required=False, min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Mín'}),
    )
    price_max = forms.DecimalField(
        required=False, min_value=0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': 'Máx'}),
    )
    stock_min = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Mín'}),
    )
    stock_max = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Máx'}),
    )
    is_active = forms.ChoiceField(
        required=False, choices=ACTIVE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    created_at_min = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    created_at_max = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    updated_at_min = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    updated_at_max = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )

    def clean(self):
        """Valida que el mínimo no supere al máximo en los rangos."""
        cd = super().clean()
        pmin, pmax = cd.get('price_min'), cd.get('price_max')
        if pmin is not None and pmax is not None and pmin > pmax:
            self.add_error('price_max', 'El precio máximo debe ser mayor o igual al precio mínimo.')
        smin, smax = cd.get('stock_min'), cd.get('stock_max')
        if smin is not None and smax is not None and smin > smax:
            self.add_error('stock_max', 'El stock máximo debe ser mayor o igual al stock mínimo.')
        
        cmin, cmax = cd.get('created_at_min'), cd.get('created_at_max')
        if cmin is not None and cmax is not None and cmin > cmax:
            self.add_error('created_at_max', 'La fecha máxima de creación debe ser mayor o igual a la mínima.')
        
        umin, umax = cd.get('updated_at_min'), cd.get('updated_at_max')
        if umin is not None and umax is not None and umin > umax:
            self.add_error('updated_at_max', 'La fecha máxima de modificación debe ser mayor o igual a la mínima.')
        return cd

from django.forms import inlineformset_factory

from .models import Invoice, InvoiceDetail, Purchase, PurchaseDetail


class InvoiceForm(forms.ModelForm):
    """Formulario para cabecera de factura."""

    class Meta:
        model = Invoice
        fields = ['customer']
        widgets = {
            'customer': forms.Select(attrs={
                'class': 'form-select',
            }),
        }


InvoiceDetailFormSet = inlineformset_factory(
    Invoice,
    InvoiceDetail,
    fields=['product', 'quantity', 'unit_price'],
    extra=3,
    can_delete=True,
    widgets={
        'product': forms.Select(attrs={
            'class': 'form-select',
        }),
        'quantity': forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
        }),
        'unit_price': forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0.01',
        }),
    }
)


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = ['supplier']
        widgets = {
            'supplier': forms.Select(attrs={'class': 'form-select'}),
        }


PurchaseDetailFormSet = inlineformset_factory(
    Purchase,
    PurchaseDetail,
    fields=['product', 'quantity', 'unit_cost'],
    extra=3,
    can_delete=True,
    widgets={
        'product': forms.Select(attrs={'class': 'form-select'}),
        'quantity': forms.NumberInput(attrs={
            'class': 'form-control',
            'min': 1,
        }),
        'unit_cost': forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.01',
            'min': '0.01',
        }),
    }
)