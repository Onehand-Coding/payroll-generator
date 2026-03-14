"""
Payroll Generator Package
Automated payroll document generation for government assistance programs
"""

__version__ = "1.0.0"
__author__ = "Your Name"

from .config import PayrollConfig
from .generator import PayrollGenerator
from .data_loader import DataLoader, PayrollRecord
from .excel_writer import ExcelWriter

__all__ = [
    'PayrollConfig',
    'PayrollGenerator',
    'DataLoader',
    'PayrollRecord',
    'ExcelWriter'
]
