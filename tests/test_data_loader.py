"""Tests for payroll_generator data loader module"""

import pytest
import pandas as pd
from payroll_generator.core.data_loader import DataLoader, PayrollRecord


class TestDataLoader:
    """Test data loading and validation"""

    def test_load_csv(self, tmp_path):
        """Test loading CSV file"""
        csv_file = tmp_path / "test.csv"
        csv_file.write_text("name,amount\nJohn Doe,3000\nJane Doe,3000\n")

        df = DataLoader.load_file(str(csv_file))

        assert len(df) == 2
        assert "name" in df.columns
        assert "amount" in df.columns

    def test_load_excel(self, tmp_path):
        """Test loading Excel file"""
        pytest.importorskip("openpyxl")
        pytest.importorskip("pandas")

        excel_file = tmp_path / "test.xlsx"
        df = pd.DataFrame({"name": ["John"], "amount": [3000]})
        df.to_excel(str(excel_file), index=False)

        loaded = DataLoader.load_file(str(excel_file))

        assert len(loaded) == 1

    def test_detect_college_students(self):
        """Test payroll type detection for college students"""
        df = pd.DataFrame({"name": ["Student"], "course": ["BS CS"]})

        payroll_type = DataLoader.detect_payroll_type(df)

        assert payroll_type == "college-students"

    def test_detect_senior_citizens(self):
        """Test payroll type detection for senior citizens"""
        df = pd.DataFrame(
            {"name": ["Senior"], "birthdate": ["1940-01-01"], "age": [85]}
        )

        payroll_type = DataLoader.detect_payroll_type(df)

        assert payroll_type == "senior-citizens"

    def test_map_columns(self):
        """Test column mapping"""
        from payroll_generator.core.config import PayrollConfig

        df = pd.DataFrame(
            {
                "student_name": ["John"],
                "address": ["Address"],
                "course_year": ["BS CS 1st Year"],
                "cash": [3000],
            }
        )
        config = PayrollConfig()

        mapped = DataLoader.map_columns(df, config, "college-students")

        assert "name" in mapped.columns
        assert "address" in mapped.columns
        assert "course" in mapped.columns

    def test_validate_data_valid(self):
        """Test data validation with valid data"""
        df = pd.DataFrame({"name": ["John Doe"], "amount": [3000]})

        is_valid, errors = DataLoader.validate_data(df, "college-students")

        assert is_valid
        assert len(errors) == 0

    def test_validate_data_missing_name(self):
        """Test data validation with missing name column"""
        df = pd.DataFrame({"address": ["Somewhere"], "amount": [3000]})

        is_valid, errors = DataLoader.validate_data(df, "college-students")

        assert not is_valid
        assert "name" in errors[0]

    def test_create_records(self):
        """Test creating PayrollRecord objects"""
        df = pd.DataFrame(
            {
                "name": ["John Doe", "Jane Doe"],
                "address": ["Address 1", "Address 2"],
                "course": ["BS CS", "BS EE"],
                "amount": [3000, 5000],
            }
        )

        records = DataLoader.create_records(df, "college-students", 3000)

        assert len(records) == 2
        assert records[0].name == "John Doe"
        assert records[0].amount == 3000

    def test_create_records_with_default_amount(self):
        """Test creating records uses default amount"""
        df = pd.DataFrame({"name": ["John Doe"]})

        records = DataLoader.create_records(df, "college-students", 5000)

        assert records[0].amount == 5000

    def test_create_records_filters_empty(self):
        """Test that empty names are filtered out"""
        df = pd.DataFrame(
            {
                "name": ["John Doe", "", "   ", "None", None, "Jane Doe"],
                "amount": [3000, 3000, 3000, 3000, 3000, 3000],
            }
        )

        records = DataLoader.create_records(df, "college-students", 3000)

        assert len(records) == 2

    def test_group_by_field(self):
        """Test grouping records by field"""
        records = [
            PayrollRecord(1, "John", barangay="Barangay A"),
            PayrollRecord(2, "Jane", barangay="Barangay A"),
            PayrollRecord(3, "Bob", barangay="Barangay B"),
        ]

        groups = DataLoader.group_by_field(records, "barangay")

        assert len(groups) == 2
        assert len(groups["Barangay A"]) == 2
        assert len(groups["Barangay B"]) == 1
        assert groups["Barangay A"][0].number == 1
        assert groups["Barangay A"][1].number == 2

    def test_group_by_field_unknown(self):
        """Test grouping with unknown/missing field value"""
        records = [
            PayrollRecord(1, "John", barangay=""),
            PayrollRecord(2, "Jane"),
        ]

        groups = DataLoader.group_by_field(records, "barangay")

        assert "Unknown" in groups
        assert len(groups["Unknown"]) == 2


class TestPayrollRecord:
    """Test PayrollRecord dataclass"""

    def test_to_dict(self):
        """Test converting record to dictionary"""
        record = PayrollRecord(
            number=1, name="John Doe", address="123 Street", course="BS CS", amount=3000
        )

        result = record.to_dict()

        assert result["number"] == 1
        assert result["name"] == "John Doe"
        assert result["amount"] == 3000
