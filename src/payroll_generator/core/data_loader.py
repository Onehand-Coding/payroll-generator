"""
Data loading and validation for payroll generator
"""

import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class PayrollRecord:
    """Single payroll record"""
    number: int
    name: str
    address: str = ""
    course: str = ""
    birthdate: str = ""
    age: str = ""
    barangay: str = ""
    amount: float = 3000.0

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'number': self.number,
            'name': self.name,
            'address': self.address,
            'course': self.course,
            'birthdate': self.birthdate,
            'age': self.age,
            'barangay': self.barangay,
            'amount': self.amount
        }


class DataLoader:
    """Handles loading and validation of payroll data"""

    @staticmethod
    def load_file(file_path: str) -> pd.DataFrame:
        """
        Load data from CSV or Excel file

        Args:
            file_path: Path to the data file

        Returns:
            DataFrame with loaded data
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")

        # Determine file type and load
        if path.suffix.lower() == '.csv':
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        elif path.suffix.lower() in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")

        # Strip whitespace from column names
        df.columns = df.columns.str.strip()

        return df

    @staticmethod
    def detect_payroll_type(df: pd.DataFrame) -> str:
        """
        Auto-detect payroll type based on columns

        Args:
            df: DataFrame to analyze

        Returns:
            Detected payroll type
        """
        columns_lower = [col.lower() for col in df.columns]

        # Check for college students indicators
        if any('course' in col for col in columns_lower):
            return 'college-students'

        # Check for senior citizens / PWD indicators
        if any('birthdate' in col or 'age' in col for col in columns_lower):
            # Could be either, default to senior-citizens
            return 'senior-citizens'

        # Default
        return 'college-students'

    @staticmethod
    def map_columns(df: pd.DataFrame, config, payroll_type: str) -> pd.DataFrame:
        """
        Map input columns to standard column names

        Args:
            df: Input DataFrame
            config: PayrollConfig object
            payroll_type: Type of payroll

        Returns:
            DataFrame with standardized column names
        """
        column_mapping = {}

        if payroll_type == 'college-students':
            fields = ['name', 'address', 'course', 'amount']
        elif payroll_type == 'senior-citizens':
            fields = ['name', 'birthdate', 'age', 'barangay', 'amount']
        elif payroll_type == 'pwd':
            fields = ['name', 'birthdate', 'age', 'barangay', 'amount']
        else:
            fields = ['name', 'address', 'amount']

        for field in fields:
            found_col = config.find_column(df.columns.tolist(), payroll_type, field)
            if found_col:
                column_mapping[found_col] = field

        # Rename columns
        df_mapped = df.rename(columns=column_mapping)

        return df_mapped

    @staticmethod
    def validate_data(df: pd.DataFrame, payroll_type: str) -> Tuple[bool, List[str]]:
        """
        Validate that required columns exist

        Args:
            df: DataFrame to validate
            payroll_type: Type of payroll

        Returns:
            Tuple of (is_valid, list of error messages)
        """
        errors = []

        # Check for required 'name' column
        if 'name' not in df.columns:
            errors.append("Missing required column: 'name'")

        # Type-specific validation
        if payroll_type == 'college-students':
            # Course is helpful but not strictly required
            pass
        elif payroll_type in ['senior-citizens', 'pwd']:
            # Age or birthdate helpful but not required
            pass

        return len(errors) == 0, errors

    @staticmethod
    def create_records(df: pd.DataFrame, payroll_type: str, default_amount: float) -> List[PayrollRecord]:
        """
        Create PayrollRecord objects from DataFrame

        Args:
            df: DataFrame with mapped columns
            payroll_type: Type of payroll
            default_amount: Default amount if not specified

        Returns:
            List of PayrollRecord objects
        """
        records = []

        for idx, row in df.iterrows():
            # Get name (required)
            name = str(row.get('name', '')).strip()
            if not name or name.lower() in ['nan', 'none', '']:
                continue

            # Get amount
            amount = default_amount
            if 'amount' in df.columns:
                try:
                    amt_str = str(row.get('amount', '')).replace(',', '').replace('₱', '').strip()
                    if amt_str and amt_str.lower() not in ['nan', 'none', '']:
                        amount = float(amt_str)
                except (ValueError, AttributeError):
                    pass

            # Create record based on type
            if payroll_type == 'college-students':
                record = PayrollRecord(
                    number=idx + 1,
                    name=name,
                    address=str(row.get('address', '')).strip(),
                    course=str(row.get('course', '')).strip(),
                    amount=amount
                )
            elif payroll_type in ['senior-citizens', 'pwd']:
                record = PayrollRecord(
                    number=idx + 1,
                    name=name,
                    birthdate=str(row.get('birthdate', '')).strip(),
                    age=str(row.get('age', '')).strip(),
                    barangay=str(row.get('barangay', '')).strip(),
                    amount=amount
                )
            else:
                record = PayrollRecord(
                    number=idx + 1,
                    name=name,
                    address=str(row.get('address', '')).strip(),
                    amount=amount
                )

            records.append(record)

        return records

    @staticmethod
    def group_by_field(records: List[PayrollRecord], field: str) -> Dict[str, List[PayrollRecord]]:
        """
        Group records by a specific field (e.g., barangay)

        Args:
            records: List of PayrollRecord objects
            field: Field name to group by

        Returns:
            Dictionary mapping field values to lists of records
        """
        groups = {}

        for record in records:
            value = getattr(record, field, 'Unknown')
            if not value or value.lower() in ['nan', 'none', '']:
                value = 'Unknown'

            if value not in groups:
                groups[value] = []

            groups[value].append(record)

        # Renumber records within each group
        for group_records in groups.values():
            for idx, record in enumerate(group_records, 1):
                record.number = idx

        return groups
