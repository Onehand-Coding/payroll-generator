"""Tests for payroll_generator config module"""

import pytest
from pathlib import Path
from payroll_generator.core.config import PayrollConfig


class TestPayrollConfig:
    """Test configuration management"""

    def test_default_config(self):
        """Test default configuration values"""
        config = PayrollConfig()

        assert config.country == "Republic of the Philippines"
        assert config.province == "Province of Isabela"
        assert config.municipality == "MUNICIPALITY OF MACONACON"
        assert config.default_amount == 3000.0
        assert config.period == "CY 2025"

    def test_default_signatories(self):
        """Test default signatories are set"""
        config = PayrollConfig()

        assert "mayor" in config.signatories
        assert "accountant" in config.signatories
        assert "treasurer" in config.signatories
        assert "mswdo" in config.signatories

    def test_column_mappings_defined(self):
        """Test column mappings for all payroll types"""
        config = PayrollConfig()

        assert "college-students" in config.column_mappings
        assert "senior-citizens" in config.column_mappings
        assert "pwd" in config.column_mappings

        assert "name" in config.column_mappings["college-students"]
        assert "amount" in config.column_mappings["college-students"]

    def test_find_project_root(self):
        """Test project root detection"""
        root = PayrollConfig.find_project_root()

        assert root.exists()
        assert (root / "pyproject.toml").exists()

    def test_directories_created(self):
        """Test that required directories are created"""
        config = PayrollConfig()

        assert config.root_dir.exists()
        assert config.output_dir.exists()
        assert config.input_dir.exists()
        assert config.config_dir.exists()

    def test_find_column(self):
        """Test column finding from mappings"""
        config = PayrollConfig()

        result = config.find_column(
            ["name", "address", "course", "amount"], "college-students", "name"
        )
        assert result == "name"

        result = config.find_column(
            ["student_name", "address"], "college-students", "name"
        )
        assert result == "student_name"

    def test_to_file_creates_yaml(self, tmp_path):
        """Test saving config to YAML file"""
        config = PayrollConfig()
        config.municipality = "Test Municipality"

        config_file = tmp_path / "test_config.yaml"
        config.to_file(str(config_file))

        assert config_file.exists()

        loaded = PayrollConfig.from_file(str(config_file))
        assert loaded.municipality == "Test Municipality"

    def test_from_file_loads_correctly(self, tmp_path):
        """Test loading config from YAML file"""
        config_content = """
municipality: "TEST MUNICIPALITY"
province: "Test Province"
default_amount: 5000
period: "CY 2026"

signatories:
  mayor: "Test Mayor"
  accountant: "Test Accountant"
  treasurer: "Test Treasurer"
  mswdo: "Test MSWDO"
"""
        config_file = tmp_path / "test.yaml"
        config_file.write_text(config_content)

        config = PayrollConfig.from_file(str(config_file))

        assert config.municipality == "TEST MUNICIPALITY"
        assert config.province == "Test Province"
        assert config.default_amount == 5000
        assert config.period == "CY 2026"
        assert config.signatories["mayor"] == "Test Mayor"

    def test_cli_overrides(self):
        """Test CLI argument overrides work"""
        config = PayrollConfig()

        config.signatories["mayor"] = "New Mayor"
        config.default_amount = 5000
        config.period = "CY 2026"

        assert config.signatories["mayor"] == "New Mayor"
        assert config.default_amount == 5000
        assert config.period == "CY 2026"
