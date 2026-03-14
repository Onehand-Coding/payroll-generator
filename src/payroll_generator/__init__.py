"""
Payroll Generator Package
Automated payroll document generation for government assistance programs
"""

__version__ = "1.0.0"
__author__ = "Your Name"

# Import main modules
from .core import (
    PayrollConfig,
    PayrollGenerator,
    PayrollRecord,
    ExcelWriter
)

# Import utility functions
from .utils import find_project_root, get_input_path, get_output_path, get_config_path

__all__ = [
    'PayrollConfig',
    'PayrollGenerator',
    'PayrollRecord',
    'ExcelWriter',
    'find_project_root',
    'get_input_path',
    'get_output_path',
    'get_config_path'
]
