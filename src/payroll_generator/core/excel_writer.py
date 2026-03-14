"""
Excel document generation for payroll
"""

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from typing import List, Optional
from pathlib import Path
from .data_loader import PayrollRecord


class ExcelWriter:
    """Handles Excel document generation"""

    def __init__(self, config):
        self.config = config

    def create_payroll(
        self,
        records: List[PayrollRecord],
        payroll_type: str,
        output_file: str,
        template_file: Optional[str] = None
    ):
        """
        Create payroll Excel document

        Args:
            records: List of PayrollRecord objects
            payroll_type: Type of payroll
            output_file: Output file path
            template_file: Optional template file to use
        """
        # Create or load workbook
        resolved_template_path = self.config.root_dir / template_file if template_file else None
        if resolved_template_path and resolved_template_path.exists():
            wb = load_workbook(resolved_template_path)
            ws = wb.active
        else:
            wb = Workbook()
            ws = wb.active
            self._setup_sheet(ws, payroll_type)

        # Write header section
        self._write_header(ws, payroll_type)

        # Write data
        start_row = 9  # Data starts at row 9
        self._write_data(ws, records, payroll_type, start_row)

        # Write footer
        last_data_row = start_row + len(records) - 1
        self._write_footer(ws, last_data_row, payroll_type)

        # Save
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        wb.save(output_file)

    def _setup_sheet(self, ws, payroll_type: str):
        """Setup basic sheet properties"""
        ws.title = "Payroll"

        # Set column widths based on type
        if payroll_type == 'college-students':
            ws.column_dimensions['A'].width = 5
            ws.column_dimensions['B'].width = 6
            ws.column_dimensions['C'].width = 30
            ws.column_dimensions['D'].width = 35
            ws.column_dimensions['E'].width = 25
            ws.column_dimensions['F'].width = 15
            ws.column_dimensions['G'].width = 30
        else:  # senior-citizens, pwd
            ws.column_dimensions['A'].width = 5
            ws.column_dimensions['B'].width = 6
            ws.column_dimensions['C'].width = 30
            ws.column_dimensions['D'].width = 15
            ws.column_dimensions['E'].width = 8
            ws.column_dimensions['F'].width = 25
            ws.column_dimensions['G'].width = 15
            ws.column_dimensions['H'].width = 30

    def _write_header(self, ws, payroll_type: str):
        """Write header section"""
        # Title section
        ws['B1'] = self.config.country
        ws['B2'] = self.config.province
        ws['B3'] = self.config.municipality
        ws['B5'] = "CASH ASSISTANCE PAYROLL"

        # Payroll type
        if payroll_type == 'college-students':
            ws['D6'] = "FOR COLLEGE STUDENTS"
        elif payroll_type == 'senior-citizens':
            ws['D6'] = "for Senior Citizens"
        elif payroll_type == 'pwd':
            ws['D6'] = "for Persons with Disabilities"

        # Period
        ws['B7'] = f"             For the payment of FINANCIAL ASSISTANCE for the period of {self.config.period}."

        # Column headers
        if payroll_type == 'college-students':
            ws['B8'] = "NO."
            ws['C8'] = "NAME OF STUDENT"
            ws['D8'] = "ADDRESS"
            ws['E8'] = "COURSE & YEAR"
            ws['F8'] = "AMOUNT RECEIVED"
            ws['G8'] = "SIGNATURE/THUMBMARK"
        else:
            ws['B8'] = "NO."
            ws['C8'] = "N A M E"
            ws['D8'] = "BIRTHDATE"
            ws['E8'] = "AGE"
            ws['F8'] = "BARANGAY"
            ws['G8'] = "AMOUNT RECEIVED"
            ws['H8'] = "SIGNATURE OR THUMBMARK"

        # Style headers
        title_font = Font(bold=True, size=11)
        header_font = Font(bold=True, size=10)
        center_align = Alignment(horizontal='center', vertical='center')

        for row in [1, 2, 3, 5]:
            ws[f'B{row}'].font = title_font
            ws[f'B{row}'].alignment = center_align

        ws['D6'].font = Font(bold=True, size=10)
        ws['D6'].alignment = center_align

        # Header row styling
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        header_fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")

        end_col = 'G' if payroll_type == 'college-students' else 'H'
        for col in range(ord('B'), ord(end_col) + 1):
            cell = ws[f'{chr(col)}8']
            cell.font = header_font
            cell.alignment = center_align
            cell.border = thin_border
            cell.fill = header_fill

    def _write_data(self, ws, records: List[PayrollRecord], payroll_type: str, start_row: int):
        """Write data rows"""
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for idx, record in enumerate(records):
            row = start_row + idx

            if payroll_type == 'college-students':
                ws[f'B{row}'] = record.number
                ws[f'C{row}'] = record.name
                ws[f'D{row}'] = record.address
                ws[f'E{row}'] = record.course
                ws[f'F{row}'] = f"{record.amount:,.0f}".replace(",", ", ")
                ws[f'G{row}'] = ""

                # Styling
                ws[f'B{row}'].alignment = Alignment(horizontal='center')
                ws[f'F{row}'].alignment = Alignment(horizontal='center')

                for col in ['B', 'C', 'D', 'E', 'F', 'G']:
                    ws[f'{col}{row}'].border = thin_border

            else:  # senior-citizens, pwd
                ws[f'B{row}'] = record.number
                ws[f'C{row}'] = record.name
                ws[f'D{row}'] = record.birthdate
                ws[f'E{row}'] = record.age
                ws[f'F{row}'] = record.barangay
                ws[f'G{row}'] = f"{record.amount:,.0f}".replace(",", ", ")
                ws[f'H{row}'] = ""

                # Styling
                ws[f'B{row}'].alignment = Alignment(horizontal='center')
                ws[f'E{row}'].alignment = Alignment(horizontal='center')
                ws[f'G{row}'].alignment = Alignment(horizontal='center')

                for col in ['B', 'C', 'D', 'E', 'F', 'G', 'H']:
                    ws[f'{col}{row}'].border = thin_border

    def _write_footer(self, ws, last_data_row: int, payroll_type: str):
        """Write footer with signatories"""
        # Add some spacing
        footer_start = last_data_row + 3

        bold_font = Font(bold=True)
        center_align = Alignment(horizontal='center')

        # Certification text
        ws[f'B{footer_start}'] = "We hereby certify that the cash assistance were distributed to all qualified beneficiaries."
        ws[f'B{footer_start}'].font = bold_font

        # Signatories
        sig_row = footer_start + 2

        # Mayor signature
        ws[f'B{sig_row}'] = "Prepared by:"
        ws[f'B{sig_row + 2}'] = self.config.signatories.get('mswdo', '[MSWDO NAME]')
        ws[f'B{sig_row + 2}'].font = bold_font
        ws[f'B{sig_row + 2}'].alignment = center_align
        ws[f'B{sig_row + 3}'] = "MSWDO"
        ws[f'B{sig_row + 3}'].alignment = center_align

        # Accountant signature
        ws[f'D{sig_row}'] = "Certified Correct:"
        ws[f'D{sig_row + 2}'] = self.config.signatories.get('accountant', '[ACCOUNTANT NAME]')
        ws[f'D{sig_row + 2}'].font = bold_font
        ws[f'D{sig_row + 2}'].alignment = center_align
        ws[f'D{sig_row + 3}'] = "Municipal Accountant"
        ws[f'D{sig_row + 3}'].alignment = center_align

        # Treasurer signature
        ws[f'F{sig_row}'] = "Certified Cash Available:"
        ws[f'F{sig_row + 2}'] = self.config.signatories.get('treasurer', '[TREASURER NAME]')
        ws[f'F{sig_row + 2}'].font = bold_font
        ws[f'F{sig_row + 2}'].alignment = center_align
        ws[f'F{sig_row + 3}'] = "Municipal Treasurer"
        ws[f'F{sig_row + 3}'].alignment = center_align

        # Mayor approval
        approval_row = sig_row + 5
        ws[f'D{approval_row}'] = "Approved by:"
        ws[f'D{approval_row + 2}'] = self.config.signatories.get('mayor', '[MAYOR NAME]')
        ws[f'D{approval_row + 2}'].font = bold_font
        ws[f'D{approval_row + 2}'].alignment = center_align
        ws[f'D{approval_row + 3}'] = "Municipal Mayor"
        ws[f'D{approval_row + 3}'].alignment = center_align
