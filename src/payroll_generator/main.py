#!/usr/bin/env python3
"""
Payroll Generator CLI
Generates formatted payroll documents from CSV/Excel data sources
"""

import argparse
import sys
from pathlib import Path

from payroll_generator.core.generator import PayrollGenerator
from payroll_generator.core.config import PayrollConfig
from payroll_generator.logging_config import setup_logging


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate formatted payroll documents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python -m payroll_generator --type college-students --source data.csv

  # With custom signatories
  python -m payroll_generator --type college-students --source data.csv \\
      --mayor "Hon. John Doe" --accountant "Jane Smith"

  # Custom output and amount
  python -m payroll_generator --type senior-citizens --source seniors.xlsx \\
      --output payroll_2025.xlsx --amount 5000

  # Split by barangay
  python -m payroll_generator --type pwd --source pwd_data.csv --split-by barangay
  
  # Create a default config file
  python -m payroll_generator --create-config
  python -m payroll_generator --create-config my_config.yaml
        """,
    )

    parser.add_argument(
        "--source",
        required=False,
        help="Source data file (CSV or Excel)",
    )

    parser.add_argument(
        "--type",
        choices=["college-students", "senior-citizens", "pwd"],
        help="Type of payroll (auto-detected if not specified)",
    )

    parser.add_argument(
        "--output",
        help="Output filename (default: auto-generated based on type and date)",
    )

    parser.add_argument(
        "--split-by",
        choices=["barangay", "none"],
        default="none",
        help="Split output into separate files by barangay",
    )

    parser.add_argument("--mayor", help="Mayor name")
    parser.add_argument("--accountant", help="Accountant name")
    parser.add_argument("--treasurer", help="Treasurer name")
    parser.add_argument("--mswdo", help="MSWDO name")

    parser.add_argument(
        "--amount",
        type=float,
        help="Default amount for each beneficiary (default: 3000)",
    )

    parser.add_argument(
        "--period",
        help="Period description (default: CY 2025)",
    )

    parser.add_argument(
        "--config",
        help="Path to configuration YAML file",
    )

    parser.add_argument(
        "--template",
        help="Path to custom template file",
    )

    parser.add_argument(
        "--create-config",
        nargs="?",
        const="default_config.yaml",
        help="Create a default configuration YAML file in the configs directory (optional: specify filename)",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing output files",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate input without generating output",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed progress information",
    )

    args = parser.parse_args()

    logger = setup_logging(verbose=args.verbose)

    if args.create_config is not None:
        config_filename = args.create_config
        config_instance = PayrollConfig()
        config_path = config_instance.config_dir / config_filename

        config_instance.to_file(str(config_path))
        logger.info("Configuration file created: %s", config_path)
        logger.info("Location: %s", config_path.parent)
        return 0

    if not args.source:
        logger.error("--source is required when not using --create-config")
        return 1

    temp_config = PayrollConfig()
    source_path = Path(args.source)

    if not source_path.exists():
        input_path = temp_config.input_dir / args.source
        if input_path.exists():
            source_path = input_path
        else:
            logger.error("Source file '%s' not found", args.source)
            logger.error(
                "Looked in: %s and %s", Path(args.source).absolute(), input_path
            )
            return 1

    try:
        if args.config:
            config_path = Path(args.config)
            if not config_path.exists():
                config_path_in_config_dir = temp_config.config_dir / args.config
                if config_path_in_config_dir.exists():
                    config = PayrollConfig.from_file(str(config_path_in_config_dir))
                else:
                    logger.error("Config file '%s' not found", args.config)
                    logger.error(
                        "Looked in: %s and %s",
                        config_path.absolute(),
                        config_path_in_config_dir,
                    )
                    return 1
            else:
                config = PayrollConfig.from_file(args.config)
        else:
            config = PayrollConfig()

        if args.mayor:
            config.signatories["mayor"] = args.mayor
        if args.accountant:
            config.signatories["accountant"] = args.accountant
        if args.treasurer:
            config.signatories["treasurer"] = args.treasurer
        if args.mswdo:
            config.signatories["mswdo"] = args.mswdo
        if args.amount:
            config.default_amount = args.amount
        if args.period:
            config.period = args.period

    except Exception as e:
        logger.error("Error loading configuration: %s", e)
        if args.verbose:
            import traceback

            traceback.print_exc()
        return 1

    try:
        generator = PayrollGenerator(config)

        if args.verbose:
            logger.info("Loading data from: %s", args.source)

        result = generator.generate(
            source_file=str(source_path),
            payroll_type=args.type,
            output_file=args.output,
            split_by=args.split_by if args.split_by != "none" else None,
            template_file=args.template,
            force=args.force,
            dry_run=args.dry_run,
            verbose=args.verbose,
        )

        if args.dry_run:
            logger.info("Dry run completed successfully")
            logger.info("Would process %s records", result["total_records"])
            if result.get("split_groups"):
                logger.info(
                    "Would create %s separate files", len(result["split_groups"])
                )
        else:
            logger.info("Payroll generation completed successfully!")
            logger.info("Total records: %s", result["total_records"])
            total_str = f"PHP {result['total_amount']:,.2f}"
            logger.info("Total amount: %s", total_str)

            if isinstance(result["output_files"], list):
                logger.info("Generated %s files:", len(result["output_files"]))
                for file in result["output_files"]:
                    logger.info("  -> %s", file)
            else:
                logger.info("Output file: %s", result["output_files"])

    except Exception as e:
        logger.error("Error: %s", e)
        if args.verbose:
            import traceback

            traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
