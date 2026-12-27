"""Excel exporter for pharmacy management system."""

import datetime
from decimal import Decimal
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ExcelExporter:
    """Excel exporter for pharmacy management reports."""

    # Currency format
    CURRENCY_FORMAT = '#,##0.00'
    DATE_FORMAT = 'yyyy-mm-dd'

    @staticmethod
    def format_arabic_header(text):
        """Format Arabic header with right alignment."""
        return {
            'font': Font(
                bold=True,
                size=11,
                color='FFFFFF',
            ),
            'fill': PatternFill(
                start_color='2C3E50',
                end_color='2C3E50',
            ),
            'alignment': Alignment(
                horizontal='right',
                vertical='center',
                wrap_text=True,
            ),
            'font_name': 'Cairo',
        }

    @staticmethod
    def format_currency_cell(value):
        """Format currency cell."""
        if value is None:
            return '0.00'
        try:
            return f"{Decimal(str(value)):,.2f}"
        except:
            return '0.00'

    @staticmethod
    def format_date_cell(value):
        """Format date cell."""
        if value is None:
            return ''
        if isinstance(value, datetime):
            return value.strftime(ExcelExporter.DATE_FORMAT)
        return str(value)

    @classmethod
    def export_medicines(cls, medicines, filename=None):
        """
        Export medicines list to Excel.
        
        Args:
            medicines: List of medicine objects or dicts
            filename: Output file path (optional, prompts if not provided)
        """
        try:
            data = []
            for med in medicines:
                data.append({
                    'اسم الدواء': med.get('name', '') if isinstance(med, dict) else med.name or '',
                    'اسم المادة الفعالة': med.get('generic_name', '') if isinstance(med, dict) else med.generic_name or '',
                    'الباركود': med.get('barcode', '') if isinstance(med, dict) else med.barcode or '',
                    'الفئة': med.get('category', {}).get('name', '') if isinstance(med, dict) and med.get('category') else '',
                    'الشركة المصنعة': med.get('manufacturer', '') if isinstance(med, dict) else med.manufacturer or '',
                    'الوحدة الأساسية': med.get('base_unit', '') if isinstance(med, dict) else med.base_unit or '',
                    'عامل التحويل': med.get('conversion_factor', 1) if isinstance(med, dict) else med.conversion_factor or 1,
                    'الحد الأدنى للمخزون': med.get('minimum_stock', 0) if isinstance(med, dict) else med.minimum_stock or 0,
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'الأدوية', [
                'اسم الدواء',
                'اسم المادة الفعالة', 
                'الباركود',
                'الفئة',
                'الشركة المصنعة',
                'الوحدة الأساسية',
                'عامل التحويل',
                'الحد الأدنى للمخزون',
            ])
            
        except Exception as e:
            print(f"Error exporting medicines: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_inventory(cls, inventory_data, filename=None):
        """
        Export inventory report to Excel.
        
        Args:
            inventory_data: List of dicts with inventory info
            filename: Output file path
        """
        try:
            data = []
            for item in inventory_data:
                data.append({
                    'اسم الدواء': item.get('name', ''),
                    'الوحدة': item.get('unit', ''),
                    'الكمية الحالية': item.get('quantity', 0),
                    'الحد الأدنى': item.get('minimum_stock', 0),
                    'الحالة': item.get('status', ''),
                    'القيمة': item.get('value', 0),
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'المخزون الحالي', [
                'اسم الدواء',
                'الوحدة',
                'الكمية الحالية',
                'الحد الأدنى',
                'الحالة',
                'القيمة',
            ])
            
        except Exception as e:
            print(f"Error exporting inventory: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_batches(cls, batches, filename=None):
        """
        Export medicine batches to Excel.
        
        Args:
            batches: List of batch dicts
            filename: Output file path
        """
        try:
            data = []
            for batch in batches:
                expiry_days = cls._days_until_expiry(batch.get('expiry_date'))
                data.append({
                    'اسم الدواء': batch.get('medicine_name', ''),
                    'رقم الدفعة': batch.get('batch_number', ''),
                    'تاريخ الإنتاج': batch.get('production_date', ''),
                    'تاريخ الانتهاء': batch.get('expiry_date', ''),
                    'الكمية': batch.get('quantity', 0),
                    'سعر الشراء': batch.get('purchase_price', 0),
                    'سعر البيع': batch.get('selling_price', 0),
                    'Days Until Expiry': expiry_days,
                    'Status': cls._batch_status(expiry_days),
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Medicine Batches', [
                'اسم الدواء',
                'Batch Number',
                'Production Date',
                'Expiry Date',
                'Quantity',
                'Purchase Price',
                'Selling Price',
                'Days Until Expiry',
                'Status',
            ])
            
        except Exception as e:
            print(f"Error exporting batches: {e}")
            import traceback
            traceback.print_exc()

    @staticmethod
    def _days_until_expiry(expiry_date):
        """Calculate days until expiry."""
        if not expiry_date:
            return 'Never'
        try:
            if isinstance(expiry_date, datetime):
                delta = (expiry_date - datetime.now()).days
                if delta < 0:
                    return 'Expired'
                return delta
            return str(expiry_date)
        except:
            return 'Never'

    @staticmethod
    def _batch_status(days):
        """Get batch status based on days until expiry."""
        if days is None or days < 0:
            return 'Expired'
        elif days <= 30:
            return 'Expires within 30 days'
        elif days <= 60:
            return 'Expires within 60 days'
        elif days <= 90:
            return 'Expires within 90 days'
        else:
            return 'Available'

    @classmethod
    def export_low_stock(cls, low_stock_medicines, filename=None):
        """
        Export low stock medicines to Excel.
        
        Args:
            low_stock_medicines: List of low stock medicine dicts
            filename: Output file path
        """
        try:
            data = []
            for med in low_stock_medicines:
                data.append({
                    'اسم الدواء': med.get('name', ''),
                    'Category': med.get('category', {}).get('name', '') if med.get('category') else '',
                    'Unit': med.get('base_unit', ''),
                    'Current Quantity': med.get('quantity', 0),
                    'Minimum Stock': med.get('minimum_stock', 0),
                    'Shortage': med.get('minimum_stock', 0) - med.get('quantity', 0),
                    'Value': med.get('value', 0),
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Low Stock Medicines', [
                'Medicine Name',
                'Category',
                'Unit',
                'Current Quantity',
                'Minimum Stock',
                'Shortage',
                'Value',
            ])
            
        except Exception as e:
            print(f"Error exporting low stock: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_expired(cls, expired_medicines, filename=None):
        """
        Export expired medicines to Excel.
        
        Args:
            expired_medicines: List of expired medicine dicts
            filename: Output file path
        """
        try:
            data = []
            for med in expired_medicines:
                data.append({
                    'Medicine Name': med.get('name', ''),
                    'Generic Name': med.get('generic_name', ''),
                    'Batch Number': med.get('batch_number', ''),
                    'Expiry Date': med.get('expiry_date', ''),
                    'Unit': med.get('base_unit', ''),
                    'Quantity': med.get('quantity', 0),
                    'Value': med.get('value', 0),
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Expired Medicines', [
                'Medicine Name',
                'Generic Name',
                'Batch Number',
                'Expiry Date',
                'Unit',
                'Quantity',
                'Value',
            ])
            
        except Exception as e:
            print(f"Error exporting expired: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_near_expiry(cls, near_expiry_medicines, filename=None):
        """
        Export near-expiry medicines to Excel.
        
        Args:
            near_expiry_medicines: List of near-expiry medicine dicts
            filename: Output file path
        """
        try:
            data = []
            for med in near_expiry_medicines:
                days = med.get('days_until_expiry', 999)
                data.append({
                    'Medicine Name': med.get('name', ''),
                    'Unit': med.get('base_unit', ''),
                    'Current Quantity': med.get('quantity', 0),
                    'Minimum Stock': med.get('minimum_stock', 0),
                    'Days Until Expiry': days,
                    'Status': med.get('status', ''),
                    'Value': med.get('value', 0),
                })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Near-Expiry Medicines', [
                'Medicine Name',
                'Unit',
                'Current Quantity',
                'Minimum Stock',
                'Days Until Expiry',
                'Status',
                'Value',
            ])
            
        except Exception as e:
            print(f"Error exporting near expiry: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_sales(cls, sales, filename=None):
        """
        Export sales invoices to Excel.
        
        Args:
            sales: List of sale dicts
            filename: Output file path
        """
        try:
            data = []
            for sale in sales:
                for item in sale.get('items', []):
                    data.append({
                        'Invoice #': sale.get('invoice_number', ''),
                        'Date': sale.get('date', ''),
                        'Cashier': sale.get('cashier_name', ''),
                        'Medicine Name': item.get('medicine_name', ''),
                        'Barcode': item.get('barcode', ''),
                        'Quantity': item.get('quantity', 0),
                        'Unit': item.get('unit', ''),
                        'Price': item.get('unit_price', 0),
                        'Discount': item.get('discount', 0),
                        'Total': item.get('line_total', 0),
                    })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Sales Invoices', [
                'Invoice #',
                'Date',
                'Cashier',
                'Medicine Name',
                'Barcode',
                'Quantity',
                'Unit',
                'Price',
                'Discount',
                'Total',
            ])
            
        except Exception as e:
            print(f"Error exporting sales: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_purchases(cls, purchases, filename=None):
        """
        Export purchases to Excel.
        
        Args:
            purchases: List of purchase dicts
            filename: Output file path
        """
        try:
            data = []
            for purchase in purchases:
                for item in purchase.get('items', []):
                    data.append({
                        'Purchase #': purchase.get('purchase_number', ''),
                        'Date': purchase.get('date', ''),
                        'Supplier': purchase.get('supplier_name', ''),
                        'Medicine Name': item.get('medicine_name', ''),
                        'Batch #': item.get('batch_number', ''),
                        'Quantity': item.get('quantity', 0),
                        'Purchase Price': item.get('purchase_price', 0),
                        'Selling Price': item.get('selling_price', 0),
                        'Line Total': item.get('line_total', 0),
                    })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Purchases', [
                'Purchase #',
                'Date',
                'Supplier',
                'Medicine Name',
                'Batch #',
                'Quantity',
                'Purchase Price',
                'Selling Price',
                'Line Total',
            ])
            
        except Exception as e:
            print(f"Error exporting purchases: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def export_returns(cls, returns, filename=None):
        """
        Export sales returns to Excel.
        
        Args:
            returns: List of return dicts
            filename: Output file path
        """
        try:
            data = []
            for r in returns:
                for item in r.get('items', []):
                    data.append({
                        'Return #': r.get('return_id', ''),
                        'Return Date': r.get('return_date', ''),
                        'Cashier': r.get('cashier_name', ''),
                        'Medicine Name': item.get('medicine_name', ''),
                        'Original Quantity': item.get('original_quantity', 0),
                        'Returned Quantity': item.get('returned_quantity', 0),
                        'Refund Amount': item.get('refund_amount', 0),
                        'Return Reason': item.get('reason', ''),
                    })
            
            df = pd.DataFrame(data)
            cls._write_to_excel(df, 'Sales Returns', [
                'Return #',
                'Return Date',
                'Cashier',
                'Medicine Name',
                'Original Quantity',
                'Returned Quantity',
                'Refund Amount',
                'Return Reason',
            ])
            
        except Exception as e:
            print(f"Error exporting returns: {e}")
            import traceback
            traceback.print_exc()

    @classmethod
    def _write_to_excel(cls, df, sheet_name, columns):
        """
        Write DataFrame to Excel file.
        
        Args:
            df: pandas DataFrame
            sheet_name: Sheet name
            columns: Column order/names
        """
        try:
            # Reorder columns to match specified order
            ordered_cols = [col for col in columns if col in df.columns]
            ordered_df = df[ordered_cols] if ordered_cols else df
            
            # Create workbook and add worksheet
            wb = Workbook()
            ws = wb.active
            ws.title = sheet_name
            
            # Write headers
            for col_idx, column_name in enumerate(ordered_df.columns, 1):
                cell = ws.cell(row=1, column=col_idx, value=column_name)
                cell.style = cls.format_arabic_header(column_name)
            
            # Write data
            for row_idx, (_, row) in enumerate(ordered_df.iterrows(), 2):
                for col_idx, value in enumerate(row, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    # Apply alignment
                    cell.alignment = Alignment(
                        horizontal='right',
                        vertical='center',
                        wrap_text=True,
                    )
                    # Format currency columns
                    if any(keyword in column_name.lower() for keyword in ['price', 'total', 'value', 'cost', 'amount'] 
                           for column_name in ordered_df.columns):
                        try:
                            cell.number_format = ExcelExporter.CURRENCY_FORMAT
                        except:
                            pass
                    # Format date columns
                    elif any(keyword in column_name.lower() for keyword in ['date']):
                        try:
                            cell.number_format = ExcelExporter.DATE_FORMAT
                        except:
                            pass
            
            # Adjust column widths
            for col_idx in range(1, len(ordered_df.columns) + 1):
                max_length = 10
                for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=col_idx, max_col=col_idx):
                    for cell in row:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                adjusted_width = max(max_length + 2, 12)
                ws.column_dimensions[get_column_letter(col_idx)].width = adjusted_width
            
            # Save file
            import os
            from tkinter import filedialog
            
            if not filename:
                filename = filedialog.asksaveasfilename(
                    defaultextension='.xlsx',
                    filetypes=[('Excel files', '*.xlsx'), ('All files', '*.*)'],
                    title='Save Excel File',
                )
            
            if filename:
                wb.save(filename)
                print(f"Excel file saved: {filename}")
                
        except Exception as e:
            print(f"Error writing Excel: {e}")
            import traceback
            traceback.print_exc()


def export_medicines_to_excel(medicines, filename=None):
    """Convenience function to export medicines to Excel."""
    ExcelExporter.export_medicines(medicines, filename)


def export_inventory_to_excel(inventory_data, filename=None):
    """Convenience function to export inventory to Excel."""
    ExcelExporter.export_inventory(inventory_data, filename)


def export_batches_to_excel(batches, filename=None):
    """Convenience function to export batches to Excel."""
    ExcelExporter.export_batches(batches, filename)


def export_low_stock_to_excel(low_stock_medicines, filename=None):
    """Convenience function to export low stock to Excel."""
    ExcelExporter.export_low_stock(low_stock_medicines, filename)


def export_expired_to_excel(expired_medicines, filename=None):
    """Convenience function to export expired to Excel."""
    ExcelExporter.export_expired(expired_medicines, filename)


def export_near_expiry_to_excel(near_expiry_medicines, filename=None):
    """Convenience function to export near-expiry to Excel."""
    ExcelExporter.export_near_expiry(near_expiry_medicines, filename)


def export_sales_to_excel(sales, filename=None):
    """Convenience function to export sales to Excel."""
    ExcelExporter.export_sales(sales, filename)


def export_purchases_to_excel(purchases, filename=None):
    """Convenience function to export purchases to Excel."""
    ExcelExporter.export_purchases(purchases, filename)


def export_returns_to_excel(returns, filename=None):
    """Convenience function to export returns to Excel."""
    ExcelExporter.export_returns(returns, filename)