#!/usr/bin/env python3
"""
Payroll Generator CLI
Generates formatted payroll documents from CSV/Excel data sources
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
from payroll_generator.core.generator import PayrollGenerator
from payroll_generator.core.config import PayrollConfig


def main():
    parser = argparse.ArgumentParser(
        description='Generate formatted payroll documents',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python generate_payroll.py --type college-students --source data.csv

  # With custom signatories
  python generate_payroll.py --type college-students --source data.csv \\
      --mayor "Hon. John Doe" --accountant "Jane Smith"

  # Custom output and amount
  python generate_payroll.py --type senior-citizens --source seniors.xlsx \\
      --output payroll_2025.xlsx --amount 5000

  # Split by barangay
  python generate_payroll.py --type pwd --source pwd_data.csv --split-by barangay
  
  # Create a default config file
  python generate_payroll.py --create-config
  python generate_payroll.py --create-config my_config.yaml
        """
    )

    # Arguments (source is not required when creating config)
    parser.add_argument(
        '--source',
        required=False,
        help='Source data file (CSV or Excel)'
    )

    parser.add_argument(
        '--type',
        choices=['college-students', 'senior-citizens', 'pwd'],
        help='Type of payroll (auto-detected if not specified)'
    )

    # Output options
    parser.add_argument(
        '--output',
        help='Output filename (default: auto-generated based on type and date)'
    )

    parser.add_argument(
        '--split-by',
        choices=['barangay', 'none'],
        default='none',
        help='Split output into separate files by barangay'
    )

    # Signatories
    parser.add_argument('--mayor', help='Mayor name')
    parser.add_argument('--accountant', help='Accountant name')
    parser.add_argument('--treasurer', help='Treasurer name')
    parser.add_argument('--mswdo', help='MSWDO name')

    # Payroll details
    parser.add_argument(
        '--amount',
        type=float,
        help='Default amount for each beneficiary (default: 3000)'
    )

    parser.add_argument(
        '--period',
        help='Period description (default: CY 2025)'
    )

    # Configuration
    parser.add_argument(
        '--config',
        help='Path to configuration YAML file'
    )

    parser.add_argument(
        '--template',
        help='Path to custom template file'
    )

    parser.add_argument(
        '--create-config',
        nargs='?',
        const='default_config.yaml',
        help='Create a default configuration YAML file in the configs directory (optional: specify filename)'
    )

    # Other options
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing output files'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Validate input without generating output'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print detailed progress information'
    )

    args = parser.parse_args()

    # Handle config creation first, before other operations
    if args.create_config is not None:
        config_filename = args.create_config
        config_instance = PayrollConfig()  # Create instance to access config_dir
        config_path = config_instance.config_dir / config_filename
        
        # Create the config file
        config_instance.to_file(str(config_path))
        print(f"✅ Configuration file created: {config_path}")
        print(f"📁 Location: {config_path.parent}")
        return  # Exit after creating config

    # Validate source file is provided when not creating config
    if not args.source:
        print("❌ Error: --source is required when not using --create-config")
        sys.exit(1)

    # First, get a temporary config to access input directory
    temp_config = PayrollConfig()  # Get config to access root_dir and input_dir
    
    # Validate source file exists
    source_path = Path(args.source)
    
    # If file doesn't exist in current location, try input directory
    if not source_path.exists():
        # Try looking in input directory
        input_path = temp_config.input_dir / args.source
        if input_path.exists():
            source_path = input_path
        else:
            print(f"❌ Error: Source file '{args.source}' not found")
            print(f"   Looked in: {Path(args.source).absolute()} and {input_path}")
            sys.exit(1)

    # Load configuration
    try:
        if args.config:
            # If config file provided, try looking in config directory if not found in current location
            config_path = Path(args.config)
            if not config_path.exists():
                # Try looking in config directory (using the temporary config we created earlier)
                config_path_in_config_dir = temp_config.config_dir / args.config
                if config_path_in_config_dir.exists():
                    config = PayrollConfig.from_file(str(config_path_in_config_dir))
                else:
                    print(f"❌ Config file '{args.config}' not found")
                    print(f"   Looked in: {config_path.absolute()} and {config_path_in_config_dir}")
                    sys.exit(1)
            else:
                config = PayrollConfig.from_file(args.config)
        else:
            config = PayrollConfig()

        # Override with CLI arguments
        if args.mayor:
            config.signatories['mayor'] = args.mayor
        if args.accountant:
            config.signatories['accountant'] = args.accountant
        if args.treasurer:
            config.signatories['treasurer'] = args.treasurer
        if args.mswdo:
            config.signatories['mswdo'] = args.mswdo
        if args.amount:
            config.default_amount = args.amount
        if args.period:
            config.period = args.period

    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Create generator
    try:
        generator = PayrollGenerator(config)

        if args.verbose:
            print(f"📄 Loading data from: {args.source}")

        # Generate payroll
        result = generator.generate(
            source_file=str(source_path),
            payroll_type=args.type,
            output_file=args.output,
            split_by=args.split_by if args.split_by != 'none' else None,
            template_file=args.template,
            force=args.force,
            dry_run=args.dry_run,
            verbose=args.verbose
        )

        if args.dry_run:
            print("\n✅ Dry run completed successfully")
            print(f"📊 Would process {result['total_records']} records")
            if result.get('split_groups'):
                print(f"📁 Would create {len(result['split_groups'])} separate files")
        else:
            print("\n✅ Payroll generation completed successfully!")
            print(f"📊 Total records: {result['total_records']}")
            print(f"💰 Total amount: ₱{result['total_amount']:,.2f}")

            if isinstance(result['output_files'], list):
                print(f"📁 Generated {len(result['output_files'])} files:")
                for file in result['output_files']:
                    print(f"   → {file}")
            else:
                print(f"📁 Output file: {result['output_files']}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
