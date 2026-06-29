from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth import login
from .models import *
from decimal import Decimal, ROUND_HALF_UP
from .forms import (
    SignUpForm,
    BrandForm,
    ProductGroupForm,
    SupplierForm,
    CustomerForm,
    ProductFilterForm,
    InvoiceForm,
    InvoiceDetailFormSet,
    PurchaseForm,
    PurchaseDetailFormSet,
)
from .ProductForm import ProductForm
from .mixins import ExportListMixin
from django.db.models import ProtectedError
from shared.mixins import StaffRequiredMixin
from django.utils.decorators import method_decorator
from shared.decorators import audit_action, staff_required

@login_required
def home(request):
    context = {
        'total_brands': Brand.objects.count(),
        'total_products': Product.objects.count(),
        'total_customers': Customer.objects.count(),
        'total_invoices': Invoice.objects.count(),
        'total_purchases': Purchase.objects.count(),
        'recent_invoices': Invoice.objects.all().order_by('-id')[:5],
        'low_stock': Product.objects.filter(stock__lte=5),
    }
    return render(request, 'billing/home.html', context)
# === REGISTRO ===
class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = 'registration/signup.html'
    success_url = reverse_lazy('billing:brand_list')
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

# === BRAND (CBV) ===
class BrandListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Brand
    template_name = 'billing/brand_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Marcas'
    export_fields = ['name', 'is_active', 'created_at']
    export_headers = ['Nombre', 'Activo', 'Fecha Creación']

@login_required
@staff_required
@audit_action('CREATE_BRAND')
def brand_create(request):
    if request.method == 'POST':
        form = BrandForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Marca creada!')
            return redirect('billing:brand_list')
    else: form = BrandForm()
    return render(request, 'billing/brand_form.html', {'form':form, 'title':'Crear Marca'})

@login_required
@staff_required
@audit_action('UPDATE_BRAND')
def brand_update(request, pk):
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == 'POST':
        form = BrandForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Marca actualizada!')
            return redirect('billing:brand_list')
    else: form = BrandForm(instance=brand)
    return render(request, 'billing/brand_form.html', {'form':form, 'title':'Editar Marca'})

@login_required
@staff_required
@audit_action('DELETE_BRAND')
def brand_delete(request, pk):
    brand = get_object_or_404(Brand, pk=pk)

    if request.method == 'POST':
        try:
            brand.delete()
            messages.success(request, '¡Marca eliminada!')
        except ProtectedError:
            brand.is_active = False
            brand.save()
            messages.warning(
                request,
                'Esta marca tiene productos relacionados, se desactivó en lugar de eliminar.'
            )

        return redirect('billing:brand_list')

    return render(request, 'billing/brand_confirm_delete.html', {'object': brand})

# === PRODUCTGROUP (CBV) ===
class ProductGroupListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = ProductGroup
    template_name = 'billing/productgroup_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Grupos'
    export_fields = ['name', 'is_active']
    export_headers = ['Nombre', 'Activo']

class ProductGroupCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = ProductGroup; form_class = ProductGroupForm; template_name = 'billing/productgroup_form.html'; success_url = reverse_lazy('billing:productgroup_list')
class ProductGroupUpdateView(LoginRequiredMixin,StaffRequiredMixin, UpdateView):
    model = ProductGroup; form_class = ProductGroupForm; template_name = 'billing/productgroup_form.html'; success_url = reverse_lazy('billing:productgroup_list')
@method_decorator(audit_action('DELETE_PRODUCTGROUP'), name='dispatch')
class ProductGroupDeleteView(LoginRequiredMixin,StaffRequiredMixin, DeleteView):
    model = ProductGroup
    template_name = 'billing/productgroup_confirm_delete.html'
    success_url = reverse_lazy('billing:productgroup_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        try:
            self.object.delete()
            messages.success(request, '¡Grupo eliminado!')
        except ProtectedError:
            self.object.is_active = False
            self.object.save()
            messages.warning(
                request,
                'Este grupo tiene productos relacionados, se desactivó en lugar de eliminar.'
            )

        return redirect(self.success_url)
# === SUPPLIER (CBV) ===
class SupplierListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Supplier
    template_name = 'billing/supplier_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Proveedores'
    export_fields = ['name', 'contact_name', 'email', 'phone', 'is_active']
    export_headers = ['Nombre', 'Contacto', 'Email', 'Teléfono', 'Activo']

class SupplierCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Supplier; form_class = SupplierForm; template_name = 'billing/supplier_form.html'; success_url = reverse_lazy('billing:supplier_list')
class SupplierUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Supplier; form_class = SupplierForm; template_name = 'billing/supplier_form.html'; success_url = reverse_lazy('billing:supplier_list')
@method_decorator(audit_action('DELETE_SUPPLIER'), name='dispatch')
class SupplierDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Supplier
    template_name = 'billing/supplier_confirm_delete.html'
    success_url = reverse_lazy('billing:supplier_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        try:
            self.object.delete()
            messages.success(request, '¡Proveedor eliminado!')
        except ProtectedError:
            self.object.is_active = False
            self.object.save()
            messages.warning(
                request,
                'Este proveedor tiene productos o compras relacionados, se desactivó en lugar de eliminar.'
            )

        return redirect(self.success_url)
# === PRODUCT (CBV) ===
# ─── Definición canónica de columnas del listado de productos ────────────────
# field=None  → columna visual/HTML solamente (no se exporta a PDF/Excel)
# default     → visible por defecto
PRODUCT_COLUMNS = [
    {'key': 'image',       'header': 'Imagen',          'default': True,  'field': 'image_status'},
    {'key': 'name',        'header': 'Nombre',          'default': True,  'field': 'name'},
    {'key': 'description', 'header': 'Descripción',     'default': False, 'field': 'description'},
    {'key': 'brand',       'header': 'Marca',           'default': True,  'field': 'brand.name'},
    {'key': 'group',       'header': 'Grupo',           'default': True,  'field': 'group.name'},
    {'key': 'unit_price',  'header': 'Precio',          'default': True,  'field': 'unit_price'},
    {'key': 'stock',       'header': 'Stock',           'default': True,  'field': 'stock'},
    {'key': 'balance',     'header': 'Balance',         'default': True,  'field': 'balance'},
    {'key': 'suppliers',   'header': 'Proveedores',     'default': True,  'field': 'suppliers'},
    {'key': 'is_active',   'header': 'Estado',          'default': True,  'field': 'is_active'},
    {'key': 'created_at',  'header': 'Fecha Creación',  'default': False, 'field': 'created_at'},
    {'key': 'updated_at',  'header': 'Fecha Modif.',    'default': False, 'field': 'updated_at'},
]
_DEFAULT_KEYS = frozenset(c['key'] for c in PRODUCT_COLUMNS if c['default'])

# === PRODUCT (CBV) ===
class ProductListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Product
    template_name = 'billing/product_list.html'
    context_object_name = 'items'
    paginate_by = 10
    export_title = 'Listado de Productos'

    def get_export_value(self, obj, field):
        if field == 'image_status':
            return 'Con imagen' if obj.image else 'Sin imagen'

        return super().get_export_value(obj, field)
    # ── Columnas seleccionadas (desde ?cols= o defaults) ──────────────────────
    def _selected_keys(self):
        param = self.request.GET.get('cols', '')
        if param:
            # Sólo claves válidas
            valid = {c['key'] for c in PRODUCT_COLUMNS}
            keys = [k for k in param.split(',') if k in valid]
            if keys:
                return set(keys)
        return set(_DEFAULT_KEYS)

    # ── ExportListMixin hooks ─────────────────────────────────────────────────
    def get_export_fields(self):
        sel = self._selected_keys()
        return [c['field'] for c in PRODUCT_COLUMNS
                if c['key'] in sel and c['field'] is not None]

    def get_export_headers(self):
        sel = self._selected_keys()
        return [c['header'] for c in PRODUCT_COLUMNS
                if c['key'] in sel and c['field'] is not None]

    # ── Queryset ──────────────────────────────────────────────────────────────
    def get_queryset(self):
        qs = (super().get_queryset()
              .select_related('brand', 'group')
              .prefetch_related('suppliers'))
        self.filter_form = ProductFilterForm(self.request.GET)
        if self.filter_form.is_valid():
            cd = self.filter_form.cleaned_data
        else:
            cd = {}
        if cd.get('name'):
            qs = qs.filter(name__icontains=cd['name'])
        if cd.get('description'):
            qs = qs.filter(description__icontains=cd['description'])
        if cd.get('brand'):
            qs = qs.filter(brand=cd['brand'])
        if cd.get('group'):
            qs = qs.filter(group=cd['group'])
        if cd.get('supplier'):
            qs = qs.filter(suppliers=cd['supplier'])
        if cd.get('price_min') is not None:
            qs = qs.filter(unit_price__gte=cd['price_min'])
        if cd.get('price_max') is not None:
            qs = qs.filter(unit_price__lte=cd['price_max'])
        if cd.get('stock_min') is not None:
            qs = qs.filter(stock__gte=cd['stock_min'])
        if cd.get('stock_max') is not None:
            qs = qs.filter(stock__lte=cd['stock_max'])
        if cd.get('is_active'):
            qs = qs.filter(is_active=(cd['is_active'] == '1'))
        if cd.get('created_at_min'):
            qs = qs.filter(created_at__date__gte=cd['created_at_min'])
        if cd.get('created_at_max'):
            qs = qs.filter(created_at__date__lte=cd['created_at_max'])
        if cd.get('updated_at_min'):
            qs = qs.filter(updated_at__date__gte=cd['updated_at_min'])
        if cd.get('updated_at_max'):
            qs = qs.filter(updated_at__date__lte=cd['updated_at_max'])
        return qs.distinct()

    # ── Contexto ──────────────────────────────────────────────────────────────
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['filter_form'] = self.filter_form
        return ctx

class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'billing/product_detail.html'
    context_object_name = 'product'

class ProductCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Product; form_class = ProductForm; template_name = 'billing/product_form.html'; success_url = reverse_lazy('billing:product_list')
class ProductUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Product; form_class = ProductForm; template_name = 'billing/product_form.html'; success_url = reverse_lazy('billing:product_list')
@method_decorator(audit_action('DELETE_PRODUCT'), name='dispatch')
class ProductDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Product
    template_name = 'billing/product_confirm_delete.html'
    success_url = reverse_lazy('billing:product_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        try:
            self.object.delete()
            messages.success(request, '¡Producto eliminado!')
        except ProtectedError:
            self.object.is_active = False
            self.object.save()
            messages.warning(
                request,
                'Este producto tiene facturas asociadas, se desactivó en lugar de eliminar.'
            )

        return redirect(self.success_url)

# === CUSTOMER (CBV) ===
class CustomerListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Customer
    template_name = 'billing/customer_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Clientes'
    export_fields = ['dni', 'last_name', 'first_name', 'email', 'phone', 'is_active']
    export_headers = ['DNI/RUC', 'Apellido', 'Nombre', 'Email', 'Teléfono', 'Activo']

class CustomerCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Customer; form_class = CustomerForm; template_name = 'billing/customer_form.html'; success_url = reverse_lazy('billing:customer_list')
class CustomerUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Customer; form_class = CustomerForm; template_name = 'billing/customer_form.html'; success_url = reverse_lazy('billing:customer_list')
@method_decorator(audit_action('DELETE_CUSTOMER'), name='dispatch')
class CustomerDeleteView(LoginRequiredMixin,StaffRequiredMixin, DeleteView):
    model = Customer
    template_name = 'billing/customer_confirm_delete.html'
    success_url = reverse_lazy('billing:customer_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()

        try:
            self.object.delete()
            messages.success(request, '¡Cliente eliminado!')
        except ProtectedError:
            self.object.is_active = False
            self.object.save()
            messages.warning(
                request,
                'Este cliente tiene facturas asociadas, se desactivó en lugar de eliminar.'
            )

        return redirect(self.success_url)
# === INVOICE (FBV + FORMSET) ===
class InvoiceListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Invoice
    template_name = 'billing/invoice_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Facturas'
    export_fields = [
        'id',
        'customer',
        'invoice_date',
        'subtotal',
        'tax',
        'total',
        'is_active',
    ]
    export_headers = [
        '#',
        'Cliente',
        'Fecha',
        'Subtotal',
        'IVA',
        'Total',
        'Activo',
    ]

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .select_related('customer')
            .prefetch_related('details__product')
        )


@login_required
def invoice_create(request):
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        formset = InvoiceDetailFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            has_stock_error = False
            has_any_detail = False

            for detail_form in formset:
                if not detail_form.cleaned_data or detail_form.cleaned_data.get('DELETE'):
                    continue
                has_any_detail = True

                product = detail_form.cleaned_data.get('product')
                quantity = detail_form.cleaned_data.get('quantity')

                if quantity is not None and quantity < 1:
                    detail_form.add_error('quantity', 'La cantidad debe ser al menos 1.')
                    has_stock_error = True
                    continue

                if product and quantity and quantity > product.stock:
                    detail_form.add_error(
                        'quantity',
                        f'Solo {product.stock} unidades disponibles.'
                    )
                    has_stock_error = True

            if not has_any_detail:
                formset._non_form_errors = formset.error_class(['Debe agregar al menos un producto.'])
                has_stock_error = True

            if has_stock_error:
                return render(request, 'billing/invoice_form.html', {
                    'form': form,
                    'formset': formset,
                    'title': 'Crear Factura',
                })

            with transaction.atomic():
                invoice = form.save(commit=False)
                invoice.save()

                formset.instance = invoice
                details = formset.save()

                product_ids = [d.product_id for d in details]
                locked = {p.id: p for p in Product.objects.filter(id__in=product_ids).select_for_update()}

                for detail in details:
                    product = locked[detail.product_id]
                    product.stock = product.stock - detail.quantity
                    product.save()

                subtotal = sum(detail.subtotal for detail in invoice.details.all())
                invoice.subtotal = Decimal(subtotal).quantize(
                    Decimal('0.01'),
                    rounding=ROUND_HALF_UP
                )
                invoice.tax = (invoice.subtotal * Decimal('0.15')).quantize(
                    Decimal('0.01'),
                    rounding=ROUND_HALF_UP
                )
                invoice.total = (invoice.subtotal + invoice.tax).quantize(
                    Decimal('0.01'),
                    rounding=ROUND_HALF_UP
                )
                invoice.save()

            messages.success(
                request,
                f'¡Factura #{invoice.id} creada! Total: ${invoice.total}'
            )
            return redirect('billing:invoice_list')
    else:
        form = InvoiceForm()
        formset = InvoiceDetailFormSet()

    return render(request, 'billing/invoice_form.html', {
        'form': form,
        'formset': formset,
        'title': 'Crear Factura',
    })


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(
        Invoice.objects
        .select_related('customer')
        .prefetch_related('details__product'),
        pk=pk
    )

    return render(request, 'billing/invoice_detail.html', {
        'invoice': invoice,
    })


@method_decorator(audit_action('DELETE_INVOICE'), name='dispatch')
class InvoiceDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Invoice
    template_name = 'billing/invoice_confirm_delete.html'
    success_url = reverse_lazy('billing:invoice_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        with transaction.atomic():
            products = Product.objects.select_for_update().filter(
                invoice_details__invoice=self.object
            )
            product_map = {p.id: p for p in products}
            for detail in self.object.details.all():
                product = product_map[detail.product_id]
                product.stock += detail.quantity
            for p in product_map.values():
                p.save()
            self.object.delete()
        messages.success(request, '¡Factura eliminada! Stock restaurado.')
        return redirect(self.success_url)

# === PURCHASE (FBV + FORMSET) ===
class PurchaseListView(ExportListMixin, LoginRequiredMixin, ListView):
    model = Purchase
    template_name = 'billing/purchase_list.html'
    context_object_name = 'items'
    export_title = 'Listado de Compras'
    export_fields = ['id', 'supplier', 'purchase_date', 'subtotal', 'total', 'is_active']
    export_headers = ['#', 'Proveedor', 'Fecha', 'Subtotal', 'Total', 'Activo']

    def get_queryset(self):
        return (super().get_queryset().select_related('supplier').prefetch_related('details__product'))


@login_required
def purchase_create(request):
    if request.method == 'POST':
        form = PurchaseForm(request.POST)
        formset = PurchaseDetailFormSet(request.POST)

        if form.is_valid() and formset.is_valid():
            has_error = False
            has_any_detail = False
            for detail_form in formset:
                if not detail_form.cleaned_data or detail_form.cleaned_data.get('DELETE'):
                    continue
                has_any_detail = True
                qty = detail_form.cleaned_data.get('quantity')
                if qty is not None and qty < 1:
                    detail_form.add_error('quantity', 'La cantidad debe ser al menos 1.')
                    has_error = True

            if not has_any_detail:
                formset._non_form_errors = formset.error_class(['Debe agregar al menos un producto.'])
                has_error = True

            if has_error:
                return render(request, 'billing/purchase_form.html', {
                    'form': form, 'formset': formset, 'title': 'Nueva Compra',
                })

            with transaction.atomic():
                purchase = form.save()
                formset.instance = purchase
                details = formset.save()

                product_ids = [d.product_id for d in details]
                locked = {p.id: p for p in Product.objects.filter(id__in=product_ids).select_for_update()}

                for detail in details:
                    product = locked[detail.product_id]
                    product.stock += detail.quantity
                    product.save()

                subtotal = sum(detail.subtotal for detail in purchase.details.all())
                purchase.subtotal = Decimal(subtotal).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                purchase.total = purchase.subtotal
                purchase.save()

            messages.success(request, f'¡Compra #{purchase.id} registrada! Total: ${purchase.total}')
            return redirect('billing:purchase_list')
    else:
        form = PurchaseForm()
        formset = PurchaseDetailFormSet()

    return render(request, 'billing/purchase_form.html', {
        'form': form,
        'formset': formset,
        'title': 'Nueva Compra',
    })


@login_required
def purchase_detail(request, pk):
    purchase = get_object_or_404(
        Purchase.objects.select_related('supplier').prefetch_related('details__product'),
        pk=pk
    )
    return render(request, 'billing/purchase_detail.html', {'purchase': purchase})


@method_decorator(audit_action('DELETE_PURCHASE'), name='dispatch')
class PurchaseDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Purchase
    template_name = 'billing/purchase_confirm_delete.html'
    success_url = reverse_lazy('billing:purchase_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        with transaction.atomic():
            products = Product.objects.select_for_update().filter(
                purchase_details__purchase=self.object
            )
            product_map = {p.id: p for p in products}
            for detail in self.object.details.all():
                product = product_map[detail.product_id]
                product.stock = max(0, product.stock - detail.quantity)
            for p in product_map.values():
                p.save()
            self.object.delete()
        messages.success(request, '¡Compra eliminada! Stock ajustado.')
        return redirect(self.success_url)