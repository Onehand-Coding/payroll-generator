"""Tests for payroll_generator generator module"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch
from payroll_generator.core.generator import PayrollGenerator
from payroll_generator.core.config import PayrollConfig
from payroll_generator.core.data_loader import PayrollRecord


class TestPayrollGenerator:
    """Test PayrollGenerator class"""

    def test_init(self):
        """Test generator initialization"""
        config = PayrollConfig()
        generator = PayrollGenerator(config)

        assert generator.config == config

    def test_generate_returns_dict(self):
        """Test generate returns proper dictionary structure"""
        config = PayrollConfig()
        generator = PayrollGenerator(config)

        with patch.object(generator.data_loader, "load_file") as mock_load:
            mock_load.return_value = __import__("pandas").DataFrame(
                {"name": ["John"], "amount": [3000]}
            )

            with patch.object(
                generator.data_loader, "detect_payroll_type"
            ) as mock_detect:
                mock_detect.return_value = "college-students"

                with patch.object(generator.data_loader, "map_columns") as mock_map:
                    mock_map.return_value = __import__("pandas").DataFrame(
                        {"name": ["John"], "amount": [3000]}
                    )

                    with patch.object(
                        generator.data_loader, "validate_data"
                    ) as mock_validate:
                        mock_validate.return_value = (True, [])

                        with patch.object(
                            generator.data_loader, "create_records"
                        ) as mock_create:
                            mock_create.return_value = [
                                PayrollRecord(1, "John", amount=3000)
                            ]

                            result = generator.generate(
                                source_file="dummy.csv", dry_run=True
                            )

                            assert "total_records" in result
                            assert "total_amount" in result
                            assert "payroll_type" in result

    def test_generate_raises_on_empty_records(self):
        """Test generate raises error when no valid records"""
        config = PayrollConfig()
        generator = PayrollGenerator(config)

        with patch.object(generator.data_loader, "load_file") as mock_load:
            mock_load.return_value = __import__("pandas").DataFrame(
                {"name": ["John"], "amount": [3000]}
            )

            with patch.object(
                generator.data_loader, "detect_payroll_type"
            ) as mock_detect:
                mock_detect.return_value = "college-students"

                with patch.object(generator.data_loader, "map_columns") as mock_map:
                    mock_map.return_value = __import__("pandas").DataFrame(
                        {"name": ["John"], "amount": [3000]}
                    )

                    with patch.object(
                        generator.data_loader, "validate_data"
                    ) as mock_validate:
                        mock_validate.return_value = (True, [])

                        with patch.object(
                            generator.data_loader, "create_records"
                        ) as mock_create:
                            mock_create.return_value = []

                            with pytest.raises(ValueError, match="No valid records"):
                                generator.generate(
                                    source_file="dummy.csv", dry_run=True
                                )

    def test_generate_with_split_by(self):
        """Test generate with split by barangay"""
        config = PayrollConfig()
        generator = PayrollGenerator(config)

        with patch.object(generator.data_loader, "load_file") as mock_load:
            mock_load.return_value = __import__("pandas").DataFrame(
                {
                    "name": ["John", "Jane"],
                    "barangay": ["Brgy A", "Brgy B"],
                    "amount": [3000, 3000],
                }
            )

            with patch.object(
                generator.data_loader, "detect_payroll_type"
            ) as mock_detect:
                mock_detect.return_value = "senior-citizens"

                with patch.object(generator.data_loader, "map_columns") as mock_map:
                    df = __import__("pandas").DataFrame(
                        {
                            "name": ["John", "Jane"],
                            "barangay": ["Brgy A", "Brgy B"],
                            "amount": [3000, 3000],
                        }
                    )
                    mock_map.return_value = df

                    with patch.object(
                        generator.data_loader, "validate_data"
                    ) as mock_validate:
                        mock_validate.return_value = (True, [])

                        with patch.object(
                            generator.data_loader, "create_records"
                        ) as mock_create:
                            mock_create.return_value = [
                                PayrollRecord(
                                    1, "John", barangay="Brgy A", amount=3000
                                ),
                                PayrollRecord(
                                    2, "Jane", barangay="Brgy B", amount=3000
                                ),
                            ]

                            with patch.object(
                                generator.data_loader, "group_by_field"
                            ) as mock_group:
                                mock_group.return_value = {
                                    "Brgy A": [
                                        PayrollRecord(1, "John", barangay="Brgy A")
                                    ],
                                    "Brgy B": [
                                        PayrollRecord(1, "Jane", barangay="Brgy B")
                                    ],
                                }

                                result = generator.generate(
                                    source_file="dummy.csv",
                                    split_by="barangay",
                                    dry_run=True,
                                )

                                assert "split_groups" in result
