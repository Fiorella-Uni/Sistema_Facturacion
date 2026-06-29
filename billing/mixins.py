"""Mixins reutilizables para las vistas de la app billing."""
from datetime import datetime, date
from decimal import Decimal
from io import BytesIO

from django.http import HttpResponse
from django.utils import timezone

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class ExportListMixin:
    """Exporta a PDF o Excel el queryset (ya filtrado) de cualquier ListView.

    Es genérico: sirve para todos los listados. Para usarlo, haz que la vista
    herede de este mixin ANTES de ListView y, opcionalmente, configura:

        class ProductListView(ExportListMixin, LoginRequiredMixin, ListView):
            export_fields  = ['name', 'brand.name', 'unit_price', 'is_active']
            export_headers = ['Nombre', 'Marca', 'Precio', 'Estado']  # opcional
            export_title   = 'Listado de Productos'                    # opcional

    - Respeta los filtros porque reutiliza ``get_queryset()`` de la vista.
    - Se dispara con ``?export=pdf`` o ``?export=excel`` en la URL.
    - ``export_fields`` admite relaciones (``brand.name``), M2M (``suppliers``),
      propiedades/métodos y booleanos.
    """
    export_fields = None
    export_headers = None
    export_title = None
    export_filename = None

    # ------------------------------------------------------------------ config
    def get_export_fields(self):
        if self.export_fields:
            return list(self.export_fields)
        # Fallback: campos concretos del modelo (sin relaciones).
        return [f.name for f in self.model._meta.fields]

    def get_export_headers(self):
        if self.export_headers:
            return list(self.export_headers)
        return [f.split('.')[-1].replace('_', ' ').title() for f in self.get_export_fields()]

    def get_export_title(self):
        if self.export_title:
            return self.export_title
        meta = getattr(self, 'model', None) and self.model._meta
        return str(getattr(meta, 'verbose_name_plural', 'Listado')).title()

    def get_export_filename(self):
        base = self.export_filename or self.get_export_title()
        stamp = timezone.localtime().strftime('%Y%m%d_%H%M')
        return f'{base}_{stamp}'.replace(' ', '_')

    # ------------------------------------------------------------------- datos
    def get_export_value(self, obj, field):
        """Resuelve el valor de un campo soportando relaciones (``brand.name``),
        M2M/relaciones inversas (``suppliers``), callables/properties y booleanos."""
        value = obj
        for part in field.replace('__', '.').split('.'):
            if value is None:
                return ''
            value = getattr(value, part, '')
            # Manager M2M / relación inversa: materializar y terminar.
            # (Se comprueba antes que callable() porque los managers son callables.)
            if hasattr(value, 'all') and callable(value.all):
                return ', '.join(str(x) for x in value.all())
            if callable(value):
                value = value()
        if isinstance(value, bool):
            return 'Sí' if value else 'No'
        return '' if value is None else value

    def get_export_rows(self):
        fields = self.get_export_fields()
        return [[self.get_export_value(obj, f) for f in fields] for obj in self.get_queryset()]

    # ---------------------------------------------------------------- dispatch
    def get(self, request, *args, **kwargs):
        export = request.GET.get('export')
        if export == 'excel':
            return self.export_excel()
        if export == 'pdf':
            return self.export_pdf()
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        # Querystring sin 'page' ni 'export': sirve para que los enlaces de
        # paginación y los botones de exportar conserven los filtros activos.
        params = self.request.GET.copy()
        params.pop('page', None)
        params.pop('export', None)
        ctx['querystring'] = params.urlencode()
        return ctx

    # ------------------------------------------------------------------- Excel
    @staticmethod
    def _excel_safe(val):
        if isinstance(val, Decimal):
            return float(val)
        if isinstance(val, datetime):
            if val.tzinfo is not None:
                return timezone.localtime(val).replace(tzinfo=None)
            return val
        if isinstance(val, (int, float, str, date)):
            return val
        return str(val)

    def export_excel(self):
        headers = self.get_export_headers()
        rows = self.get_export_rows()

        wb = openpyxl.Workbook()
        ws = wb.active
        title = self.get_export_title()
        ws.title = ''.join(c for c in title if c not in '[]:*?/\\')[:31] or 'Listado'

        header_font = Font(bold=True, color='FFFFFF')
        header_fill = PatternFill(start_color='343A40', end_color='343A40', fill_type='solid')
        center = Alignment(horizontal='center', vertical='center')
        for col, head in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col, value=head)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center

        for r, row in enumerate(rows, start=2):
            for col, val in enumerate(row, start=1):
                ws.cell(row=r, column=col, value=self._excel_safe(val))

        # Ancho de columnas autoajustado (con tope para no romper el layout).
        for col, head in enumerate(headers, start=1):
            longest = max([len(str(head))] + [len(str(row[col - 1])) for row in rows]) if rows else len(str(head))
            ws.column_dimensions[get_column_letter(col)].width = min(longest + 2, 50)
        ws.freeze_panes = 'A2'

        buffer = BytesIO()
        wb.save(buffer)
        response = HttpResponse(
            buffer.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        )
        response['Content-Disposition'] = f'attachment; filename="{self.get_export_filename()}.xlsx"'
        return response

    # --------------------------------------------------------------------- PDF
    @staticmethod
    def _pdf_safe(val):
        if isinstance(val, datetime):
            val = timezone.localtime(val) if val.tzinfo else val
            return val.strftime('%d/%m/%Y %H:%M')
        if isinstance(val, date):
            return val.strftime('%d/%m/%Y')
        return '' if val is None else str(val)

    def export_pdf(self):
        headers = self.get_export_headers()
        rows = self.get_export_rows()

        buffer = BytesIO()
        page_size = landscape(A4) if len(headers) > 5 else A4
        doc = SimpleDocTemplate(
            buffer, pagesize=page_size,
            topMargin=1.2 * cm, bottomMargin=1.2 * cm,
            leftMargin=1 * cm, rightMargin=1 * cm,
            title=self.get_export_title(),
        )
        styles = getSampleStyleSheet()
        head_style = ParagraphStyle('eh', parent=styles['Normal'], fontName='Helvetica-Bold',
                                    fontSize=8, textColor=colors.white, alignment=1)
        font_size = 7 if len(headers) > 8 else 8
        body_style = ParagraphStyle('eb', parent=styles['Normal'], fontSize=font_size, leading=font_size + 2)

        elements = [
            Paragraph(self.get_export_title(), styles['Title']),
            Paragraph(
                f"Generado: {timezone.localtime().strftime('%d/%m/%Y %H:%M')} &middot; "
                f"Registros: {len(rows)}", styles['Normal']),
            Spacer(1, 0.4 * cm),
        ]

        if rows:
            data = [[Paragraph(str(h), head_style) for h in headers]]
            for row in rows:
                data.append([Paragraph(self._pdf_safe(v), body_style) for v in row])

            usable_width = page_size[0] - doc.leftMargin - doc.rightMargin
            col_width = usable_width / len(headers)
            table = Table(data, colWidths=[col_width] * len(headers), repeatRows=1)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#343A40')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F2F2F2')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LEFTPADDING', (0, 0), (-1, -1), 4),
                ('RIGHTPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(table)
        else:
            elements.append(Paragraph('Sin registros para los filtros aplicados.', styles['Normal']))

        doc.build(elements)
        response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{self.get_export_filename()}.pdf"'
        return response
