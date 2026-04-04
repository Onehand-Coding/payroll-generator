"""
Configuration management for payroll generator
"""

from dataclasses import dataclass, field
from typing import Dict, Optional
from pathlib import Path
import yaml


@dataclass
class PayrollConfig:
    """Configuration for payroll generation"""

    # Location details
    country: str = "Republic of the Philippines"
    province: str = "Province of Isabela"
    municipality: str = "MUNICIPALITY OF MACONACON"

    # Default values
    default_amount: float = 3000.0
    period: str = "CY 2025"

    # Signatories
    signatories: Dict[str, str] = field(
        default_factory=lambda: {
            "mayor": "Hon. [MAYOR NAME]",
            "accountant": "[ACCOUNTANT NAME]",
            "treasurer": "[TREASURER NAME]",
            "mswdo": "[MSWDO NAME]",
        }
    )

    # Template paths
    templates: Dict[str, str] = field(
        default_factory=lambda: {
            "college-students": "templates/college_students_template.xlsx",
            "senior-citizens": "templates/senior_citizens_template.xlsx",
            "pwd": "templates/pwd_template.xlsx",
        }
    )

    # Column mappings for different input formats
    column_mappings: Dict[str, Dict[str, list]] = field(
        default_factory=lambda: {
            "college-students": {
                "name": ["name", "student_name", "name_of_student", "full_name"],
                "address": ["address", "barangay", "location"],
                "course": ["course", "course_year", "course_&_year", "program"],
                "amount": ["amount", "amount_received", "cash"],
            },
            "senior-citizens": {
                "name": ["name", "full_name", "beneficiary"],
                "birthdate": ["birthdate", "birth_date", "date_of_birth", "dob"],
                "age": ["age"],
                "barangay": ["barangay", "address", "location"],
                "amount": ["amount", "amount_received", "cash"],
            },
            "pwd": {
                "name": ["name", "full_name", "beneficiary"],
                "birthdate": ["birthdate", "birth_date", "date_of_birth", "dob"],
                "age": ["age"],
                "barangay": ["barangay", "address", "location"],
                "amount": ["amount", "amount_received", "cash"],
            },
        }
    )

    # Output settings
    rows_per_page: int = 20
    output_dir: Path = Path("data/outputs")  # Relative to root_dir
    input_dir: Path = Path("data/inputs")  # Relative to root_dir
    config_dir: Path = Path("configs")  # Relative to root_dir
    root_dir: Path = field(
        init=False, default_factory=lambda: PayrollConfig.find_project_root()
    )

    def __post_init__(self):
        # Ensure output_dir, input_dir, and config_dir are absolute paths and exist
        self.output_dir = self.root_dir / self.output_dir
        self.input_dir = self.root_dir / self.input_dir
        self.config_dir = self.root_dir / self.config_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def find_project_root() -> Path:
        """Finds the project root directory by looking for pyproject.toml"""
        current_dir = Path(__file__).resolve()
        while current_dir != current_dir.parent:
            if (current_dir / "pyproject.toml").exists():
                return current_dir
            current_dir = current_dir.parent
        raise FileNotFoundError("Project root (pyproject.toml) not found.")

    @classmethod
    def from_file(cls, config_file: str) -> "PayrollConfig":
        """Load configuration from YAML file"""
        config_path = Path(config_file)

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")

        with open(config_path, "r") as f:
            data = yaml.safe_load(f)

        # Create a temporary instance to get the default root_dir
        temp_config = cls()
        root_dir = temp_config.root_dir

        # Resolve output_dir, input_dir and config_dir relative to root_dir if specified in config
        if "output_dir" in data:
            data["output_dir"] = root_dir / Path(data["output_dir"])
        else:
            data["output_dir"] = (
                root_dir / temp_config.output_dir
            )  # Use default relative to root

        if "input_dir" in data:
            data["input_dir"] = root_dir / Path(data["input_dir"])
        else:
            data["input_dir"] = (
                root_dir / temp_config.input_dir
            )  # Use default relative to root

        if "config_dir" in data:
            data["config_dir"] = root_dir / Path(data["config_dir"])
        else:
            data["config_dir"] = (
                root_dir / temp_config.config_dir
            )  # Use default relative to root

        # Resolve template paths relative to root_dir
        if "templates" in data:
            for key, value in data["templates"].items():
                template_path = Path(value)
                # If the template path is already absolute, keep it; otherwise make relative to root
                if template_path.is_absolute():
                    data["templates"][key] = str(template_path)
                else:
                    data["templates"][key] = str(root_dir / template_path)

        # Pass root_dir to the constructor if it's not already handled by default_factory
        # For simplicity, we'll let __post_init__ handle the final output_dir resolution
        # and ensure root_dir is set correctly.
        instance = cls(**data)
        instance.root_dir = root_dir  # Ensure root_dir is set correctly after loading
        instance.__post_init__()  # Re-run post_init to ensure output_dir is absolute and created
        return instance

    def to_file(self, config_file: str):
        """Save configuration to YAML file"""
        config_path = Path(config_file)
        config_path.parent.mkdir(parents=True, exist_ok=True)

        # Process templates - if template path exists, make it relative; otherwise keep as is
        processed_templates = {}
        for k, v in self.templates.items():
            template_path = Path(v)
            # If the template path is absolute or already exists, try to make relative
            if template_path.is_absolute() or template_path.exists():
                processed_templates[k] = str(template_path.relative_to(self.root_dir))
            else:
                # If it's a relative path that doesn't exist, keep the original path
                processed_templates[k] = str(v)

        data = {
            "country": self.country,
            "province": self.province,
            "municipality": self.municipality,
            "default_amount": self.default_amount,
            "period": self.period,
            "signatories": self.signatories,
            "templates": processed_templates,
            "column_mappings": self.column_mappings,
            "rows_per_page": self.rows_per_page,
            "output_dir": str(self.output_dir),
            "input_dir": str(self.input_dir),
            "config_dir": str(self.config_dir),
        }

        with open(config_path, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)

    def get_template_path(self, payroll_type: str) -> Path:
        """Get template path for specific payroll type"""
        template = self.templates.get(payroll_type)
        if not template:
            raise ValueError(f"No template defined for payroll type: {payroll_type}")

        return Path(template)

    def find_column(
        self, data_columns: list, payroll_type: str, field: str
    ) -> Optional[str]:
        """
        Find matching column name in data based on field mappings

        Args:
            data_columns: List of column names from input data
            payroll_type: Type of payroll (e.g., 'college-students')
            field: Field to find (e.g., 'name', 'address')

        Returns:
            Matching column name or None if not found
        """
        mappings = self.column_mappings.get(payroll_type, {}).get(field, [])

        # Normalize column names for comparison
        data_columns_lower = [col.lower().strip() for col in data_columns]

        for possible_name in mappings:
            possible_name_lower = possible_name.lower().strip()
            if possible_name_lower in data_columns_lower:
                idx = data_columns_lower.index(possible_name_lower)
                return data_columns[idx]

        return None
