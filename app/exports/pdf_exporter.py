"""PDF exporter for pharmacy management system - invoice generation."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
from decimal import Decimal


# Register Arabic font (Cairo)
ARABIC_FONT_PATH = None
fonts_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'assets', 'fonts')
if os.path.exists(fonts_dir):
    for font_file in os.listdir(fonts_dir):
        if font_file.endswith('.ttf'):
            ARABIC_FONT_PATH = os.path.join(fonts_dir, font_file)
            break

if ARABIC_FONT_PATH and os.path.exists(ARABIC_FONT_PATH):
    pdfmetrics.registerFont(TTFont('Cairo', ARABIC_FONT_PATH))


# Styles
styles = getSampleStyleSheet()

arabic_title_style = ParagraphStyle(
    'ArabicTitle',
    parent=styles['Heading1'],
    fontName='Cairo' if ARABIC_FONT_PATH else 'Helvetica-Bold',
    fontSize=16,
    textColor=HexColor('#2C3E50'),
    alignment=TA_RIGHT,
    spaceAfter=12,
)

arabic_subtitle_style = ParagraphStyle(
    'ArabicSubtitle',
    parent=styles['Heading2'],
    fontName='Cairo' if ARABIC_FONT_PATH else 'Helvetica-Bold',
    fontSize=12,
    textColor=HexColor('#34495E'),
    alignment=TA_RIGHT,
    spaceAfter=6,
)

arabic_body_style = ParagraphStyle(
    'ArabicBody',
    parent=styles['Normal'],
    fontName='Cairo' if ARABIC_FONT_PATH else 'Helvetica',
    fontSize=10,
    textColor=HexColor('#2C3E50'),
    alignment=TA_RIGHT,
    leading=14,
    spaceAfter=6,
)

arabic_center_style = ParagraphStyle(
    'ArabicCenter',
    parent=styles['Normal'],
    fontName='Cairo' if ARABIC_FONT_PATH else 'Helvetica',
    fontSize=9,
    textColor=HexColor('#5D6D7E'),
    alignment=TA_CENTER,
    leading=12,
)

arabic_right_style = ParagraphStyle(
    'ArabicRight',
    parent=styles['Normal'],
    fontName='Cairo' if ARABIC_FONT_PATH else 'Helvetica',
    fontSize=10,
    textColor=HexColor('#2C3E50'),
    alignment=TA_RIGHT,
    leading=14,
)


class PDFExporter:
    """PDF exporter for pharmacy invoices and reports."""
    
    @staticmethod
    def _get_currency_symbol():
        """Get EGP currency symbol."""
        return 'ج.م'
    
    @classmethod
    def export_invoice(cls, sale, pharmacy_info=None, filename=None):
        """
        Export a single invoice to PDF.
        
        Args:
            sale: Sale object/dict with invoice data
            pharmacy_info: Dict with pharmacy name, address, phone, logo
            filename: Output PDF file path
        """
        try:
            # Determine output filename
            if not filename:
                from tkinter import filedialog
                filename = filedialog.asksaveasfilename(
                    defaultextension='.pdf',
                    filetypes=[('PDF files', '*.pdf')],
                    title='حفظ فاتورة',
                )
            
            if not filename:
                return None
            
            # Create PDF document
            doc = SimpleDocTemplate(
                filename,
                pagesize=A4,
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm,
            )
            
            elements = []
            
            # Pharmacy header
            if pharmacy_info:
                # Pharmacy name
                name_text = Paragraph(
                    pharmacy_info.get('name', 'صيدلية النجاح'),
                    arabic_title_style
                )
                elements.append(name_text)
                
                # Address
                address_text = Paragraph(
                    pharmacy_info.get('address', 'القاهرة، مصر'),
                    arabic_body_style
                )
                elements.append(address_text)
                
                # Phone
                phone_text = Paragraph(
                    f"هاتف: {pharmacy_info.get('phone', '+20 2 1234 5678')}",
                    arabic_body_style
                )
                elements.append(phone_text)
                
                # Logo placeholder
                # elements.append(Spacer(1, 20))
                
                elements.append(Spacer(1, 12))
            
            # Invoice title
            invoice_title = Paragraph('فاتورة مبيعات', arabic_title_style)
            elements.append(invoice_title)
            
            # Invoice metadata
            meta_data = []
            if sale:
                meta_data.append([
                    'التاريخ:', cls._format_date(sale.get('created_at')),
                    'رقم الفاتورة:', str(sale.get('id', '')),
                ])
                
                cashier_name = sale.get('cashier_name', '')
                if cashier_name:
                    meta_data.append([
                        'الكاشير:', cashier_name,
                    ])
                
                meta_data.append([
                    'إجمالي المبيعات:', cls._format_currency(sale.get('amount_after_discount', 0)),
                    'خصم:', cls._format_currency(sale.get('discount', 0)),
                ])
                
                # Payment info
                paid = sale.get('paid_amount', 0)
                remaining = sale.get('remaining_amount', 0)
                if paid > 0 or remaining > 0:
                    meta_data.append([
                        'المبلغ المدفوع:', cls._format_currency(paid),
                        'المتبقي:', cls._format_currency(remaining),
                    ])
            
            if meta_data:
                meta_table = Table(meta_data, colWidths=[50*mm, 90*mm])
                meta_table.setStyle(TableStyle([
                    ('ALIGNMENT', (0, 0), (-1, -1), 'RIGHT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Cairo' if ARABIC_FONT_PATH else 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('TOPPADDING', (0, 0), (-1, -1), 4),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ]))
                elements.append(meta_table)
                elements.append(Spacer(1, 8))
            
            # Items table
            if sale and sale.get('items'):
                # Table headers
                headers = [
                    'اسم الدواء',
                    'الباركود',
                    'الكمية',
                    'السعر',
                    'الخصم',
                    'الإجمالي',
                ]
                
                # Table data
                table_data = [headers]
                total = Decimal('0')
                
                for item in sale.get('items', []):
                    medicine_name = item.get('medicine_name', '') or ''
                    barcode = item.get('barcode', '') or ''
                    quantity = item.get('quantity', 0) or 0
                    unit_price = item.get('unit_price', Decimal('0')) or Decimal('0')
                    discount = item.get('discount', Decimal('0')) or Decimal('0')
                    line_total = item.get('line_total', Decimal('0')) or Decimal('0')
                    total += line_total
                    
                    table_data.append([
                        medicine_name,
                        barcode,
                        str(quantity),
                        cls._format_currency(unit_price),
                        cls._format_currency(discount),
                        cls._format_currency(line_total),
                    ])
                
                # Add total row
                table_data.append([
                    'الإجمالي العام',
                    '',
                    '',
                    cls._format_currency(Decimal('0')),
                    cls._format_currency(Decimal('0')),
                    cls._format_currency(total),
                ])
                
                # Style the table
                table_style = TableStyle([
                    # Header row
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2C3E50')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), white),
                    ('FONTNAME', (0, 0), (-1, 0), 'Cairo' if ARABIC_FONT_PATH else 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('ALIGNMENT', (0, 0), (-1, 0), 'RIGHT'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    
                    # Data rows
                    ('FONTNAME', (0, 1), (-1, -2), 'Cairo' if ARABIC_FONT_PATH else 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -2), 8),
                    ('ALIGNMENT', (0, 1), (-1, -1), 'RIGHT'),
                    ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
                    
                    # Total row
                    ('FONTNAME', (-1, -1), (-1, -1), 'Cairo' if ARABIC_FONT_PATH else 'Helvetica-Bold'),
                    ('FONTSIZE', (-1, -1), (-1, -1), 9),
                    ('ALIGNMENT', (-1, -1), (-1, -1), 'RIGHT'),
                    ('TOPPADDING', (0, 0), (-1, -1), 3),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                    ('LINEBELOW', (0, 0), (-1, -1), 0.5, HexColor('#CCCCCC')),
                ])
                
                for i in range(1, len(table_data)):
                    table_style.add(
                        ('LINEAFTER', (i, 1), (i, -1), 0.5, HexColor('#EEEEEE')),
                    )
                
                table = Table(table_data, colWidths=[45*mm, 30*mm, 15*mm, 25*mm, 20*mm, 25*mm])
                table.setStyle(table_style)
                elements.append(table)
            
            # Build PDF
            doc.build(elements)
            print(f"PDF invoice saved: {filename}")
            return filename
            
        except Exception as e:
            print(f"Error exporting PDF invoice: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    @staticmethod
    def _format_date(date_val):
        """Format date for PDF."""
        if not date_val:
            return ''
        if isinstance(date_val, datetime):
            return date_val.strftime('%Y-%m-%d %H:%M')
        return str(date_val)
    
    @staticmethod
    def _format_currency(value):
        """Format currency value for PDF."""
        try:
            d = Decimal(str(value))
            if d >= 0:
                return f"{d:,.2f}"
            return '0.00'
        except:
            return '0.00'


def export_single_invoice_pdf(sale, pharmacy_info=None, filename=None):
    """Convenience function to export a single invoice PDF."""
    return PDFExporter.export_invoice(sale, pharmacy_info, filename)


def export_invoices_batch_sales(invoices, pharmacy_info=None, filename=None):
    """Convenience function to export multiple invoices batch."""
    # This would create a PDF with multiple invoices
    # For now, create the first one
    if invoices:
        return PDFExporter.export_invoice(invoices[0], pharmacy_info, filename)
    return None


def main():
    """PDF exporter main function."""
    pass