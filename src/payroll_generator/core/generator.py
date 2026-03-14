"""
Main payroll generator class
"""

from pathlib import Path
from typing import Optional, Dict, List
from datetime import datetime
from .config import PayrollConfig
from .data_loader import DataLoader, PayrollRecord
from .excel_writer import ExcelWriter


class PayrollGenerator:
    """Main payroll generator"""

    def __init__(self, config: PayrollConfig):
        self.config = config
        self.data_loader = DataLoader()
        self.excel_writer = ExcelWriter(config)

    def generate(
        self,
        source_file: str,
        payroll_type: Optional[str] = None,
        output_file: Optional[str] = None,
        split_by: Optional[str] = None,
        template_file: Optional[str] = None,
        force: bool = False,
        dry_run: bool = False,
        verbose: bool = False
    ) -> Dict:
        """
        Generate payroll document(s)

        Args:
            source_file: Path to source data file
            payroll_type: Type of payroll (auto-detected if None)
            output_file: Output file path (auto-generated if None)
            split_by: Field to split by (e.g., 'barangay')
            template_file: Custom template file
            force: Overwrite existing files
            dry_run: Validate without generating
            verbose: Print detailed progress

        Returns:
            Dictionary with generation results
        """
        if verbose:
            print("📂 Loading data...")

        # Load data
        df = self.data_loader.load_file(source_file)

        if verbose:
            print(f"   Loaded {len(df)} rows")

        # Detect or validate payroll type
        if not payroll_type:
            payroll_type = self.data_loader.detect_payroll_type(df)
            if verbose:
                print(f"   Auto-detected type: {payroll_type}")

        # Map columns
        df_mapped = self.data_loader.map_columns(df, self.config, payroll_type)

        # Validate data
        is_valid, errors = self.data_loader.validate_data(df_mapped, payroll_type)
        if not is_valid:
            raise ValueError(f"Data validation failed:\n" + "\n".join(f"  - {e}" for e in errors))

        if verbose:
            print("✓ Data validation passed")

        # Create records
        records = self.data_loader.create_records(df_mapped, payroll_type, self.config.default_amount)

        if not records:
            raise ValueError("No valid records found in source file")

        if verbose:
            print(f"   Created {len(records)} valid records")

        # Calculate totals
        total_amount = sum(r.amount for r in records)

        result = {
            'total_records': len(records),
            'total_amount': total_amount,
            'payroll_type': payroll_type
        }

        if dry_run:
            if split_by:
                groups = self.data_loader.group_by_field(records, split_by)
                result['split_groups'] = {k: len(v) for k, v in groups.items()}
            return result

        # Generate output
        if split_by:
            output_files = self._generate_split(
                records, payroll_type, split_by, output_file,
                template_file, force, verbose
            )
            result['output_files'] = output_files
        else:
            output_path = self._generate_single(
                records, payroll_type, output_file,
                template_file, force, verbose
            )
            result['output_files'] = output_path

        return result

    def _generate_single(
        self,
        records: List[PayrollRecord],
        payroll_type: str,
        output_file: Optional[str],
        template_file: Optional[str],
        force: bool,
        verbose: bool
    ) -> str:
        """Generate single payroll file"""
        # Determine output filename
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"payroll_{payroll_type}_{timestamp}.xlsx"
            output_path = self.config.output_dir / output_filename
        else:
            output_path = self.config.output_dir / Path(output_file)

        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if verbose:
            print(f"\n📝 Generating payroll document...")
            print(f"   Type: {payroll_type}")
            print(f"   Records: {len(records)}")
            print(f"   Output: {output_file}")

        # Generate Excel
        self.excel_writer.create_payroll(
            records, payroll_type, str(output_path), template_file
        )

        return str(output_path)

    def _generate_split(
        self,
        records: List[PayrollRecord],
        payroll_type: str,
        split_by: str,
        output_file: Optional[str],
        template_file: Optional[str],
        force: bool,
        verbose: bool
    ) -> List[str]:
        """Generate multiple payroll files split by field"""
        # Group records
        groups = self.data_loader.group_by_field(records, split_by)

        if verbose:
            print(f"\n📁 Splitting by {split_by}...")
            print(f"   Found {len(groups)} groups")

        # Determine base output name
        if output_file:
            base_path = Path(output_file)
            base_name = base_path.stem
            ext = base_path.suffix
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = f"payroll_{payroll_type}_{timestamp}"
            ext = ".xlsx"

        base_dir = self.config.output_dir
        base_dir.mkdir(parents=True, exist_ok=True)

        output_files = []

        for group_name, group_records in groups.items():
            # Sanitize group name for filename
            safe_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_'
                              for c in group_name)
            safe_name = safe_name.replace(' ', '_')

            # Create output filename
            group_output = base_dir / f"{base_name}_{safe_name}{ext}"

            # Check if exists
            if group_output.exists() and not force:
                raise FileExistsError(
                    f"Output file already exists: {group_output}\n"
                    "Use --force to overwrite"
                )

            if verbose:
                print(f"   → {group_name}: {len(group_records)} records → {group_output.name}")

            # Generate
            self.excel_writer.create_payroll(
                group_records, payroll_type, str(group_output), template_file
            )

            output_files.append(str(group_output))

        return output_files
