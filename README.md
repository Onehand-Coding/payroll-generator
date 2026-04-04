# 💰 Payroll Generator

Automated payroll document generation tool for government assistance programs. Generate formatted Excel payroll documents from CSV/Excel data sources with proper formatting, signatures, and organization.

## 🚀 Features

- ✅ Generate formatted payroll documents from CSV/Excel files
- ✅ Support for multiple payroll types (College Students, Senior Citizens, PWD)
- ✅ Auto-detection of payroll type from data
- ✅ Customizable signatories (Mayor, Accountant, Treasurer, MSWDO)
- ✅ Split output by barangay or keep consolidated
- ✅ Flexible column mapping
- ✅ Professional Excel formatting
- ✅ Validation and error checking
- ✅ Dry-run mode for testing

## 📦 Installation

```bash
# Clone or download the project
cd payroll_generator

# Install with uv (recommended)
uv sync

# Or with pip
pip install -e .
```

## 📁 Project Structure

```
payroll_generator/
│
├── src/payroll_generator/
│   ├── __init__.py
│   ├── __main__.py              # CLI entry point
│   ├── main.py                  # CLI logic
│   ├── logging_config.py        # Logging setup
│   ├── utils.py                 # Utility functions
│   └── core/
│       ├── __init__.py
│       ├── config.py            # Configuration management
│       ├── data_loader.py       # Data loading & validation
│       ├── excel_writer.py      # Excel generation
│       └── generator.py         # Main generator logic
│
├── configs/                     # Configuration files
├── data/
│   ├── inputs/                  # Source data files
│   └── outputs/                 # Generated files
├── pyproject.toml
└── README.md
```

## 🎯 Quick Start

### Basic Usage

```bash
# Generate college students payroll
python -m payroll_generator --type college-students --source data/inputs/students.csv

# Generate with custom signatories
python -m payroll_generator \
    --type college-students \
    --source students.csv \
    --mayor "Hon. Juan Dela Cruz" \
    --accountant "Maria Santos"

# Auto-detect type and split by barangay
python -m payroll_generator --source data.csv --split-by barangay
```

### Input File Format

**CSV Example (College Students):**
```csv
name,address,course,amount
"AGACIA, SAMUEL JR. D.","Brgy. Aplaya, Maconacon Isabela","BS MECH. ENG. - 2ND YEAR",3000
"AGACIA, SAMANTHA D.","Brgy. Aplaya, Maconacon Isabela","BS EDUCATION - 4TH YEAR",3000
```

**CSV Example (Senior Citizens):**
```csv
name,birthdate,age,barangay,amount
"Dela Cruz, Juan S.","1945-01-15",79,"Brgy. Poblacion",3000
"Santos, Maria P.","1943-06-20",81,"Brgy. San Jose",3000
```

## 🔧 CLI Options

### Required Arguments
- `--source FILE` - Source data file (CSV or Excel)

### Payroll Type
- `--type TYPE` - Payroll type: `college-students`, `senior-citizens`, `pwd` (auto-detected if omitted)

### Output Options
- `--output FILE` - Output filename (auto-generated if omitted)
- `--split-by FIELD` - Split into separate files by field (e.g., `barangay`)

### Signatories
- `--mayor NAME` - Mayor name
- `--accountant NAME` - Accountant name
- `--treasurer NAME` - Treasurer name
- `--mswdo NAME` - MSWDO name

### Payroll Details
- `--amount AMOUNT` - Default amount per beneficiary (default: 3000)
- `--period TEXT` - Period description (default: "CY 2025")

### Other Options
- `--config FILE` - Configuration YAML file
- `--template FILE` - Custom template file
- `--force` - Overwrite existing files
- `--dry-run` - Validate without generating output
- `--verbose` - Show detailed progress

## 📝 Examples

### Example 1: Simple Generation
```bash
python -m payroll_generator --source college_students.csv
```

### Example 2: With Custom Signatories
```bash
python -m payroll_generator \
    --type senior-citizens \
    --source seniors.xlsx \
    --mayor "Hon. Pedro Reyes" \
    --accountant "Ana Garcia" \
    --treasurer "Jose Cruz" \
    --mswdo "Linda Ramos" \
    --amount 5000
```

### Example 3: Split by Barangay
```bash
python -m payroll_generator \
    --type pwd \
    --source pwd_beneficiaries.csv \
    --split-by barangay \
    --output payroll_pwd_2025.xlsx
```

### Example 4: Dry Run (Testing)
```bash
python -m payroll_generator \
    --source data.csv \
    --dry-run \
    --verbose
```

## ⚙️ Configuration File

Create a `config.yaml` file for default settings:

```yaml
default_amount: 3000
municipality: "MUNICIPALITY OF MACONACON"
province: "Province of Isabela"
country: "Republic of the Philippines"
period: "CY 2025"

signatories:
  mayor: "Hon. Juan Dela Cruz"
  accountant: "Maria Santos"
  treasurer: "Jose Reyes"
  mswdo: "Linda Garcia"

templates:
  college_students: "templates/college_students.xlsx"
  senior_citizens: "templates/senior_citizens.xlsx"
  pwd: "templates/pwd.xlsx"
```

Use it:
```bash
python -m payroll_generator --source data.csv --config config.yaml
```

## 📊 Column Mapping

The tool automatically detects columns based on common names:

**College Students:**
- Name: `name`, `student_name`, `name_of_student`, `full_name`
- Address: `address`, `barangay`, `location`
- Course: `course`, `course_year`, `course_&_year`, `program`
- Amount: `amount`, `amount_received`, `cash`

**Senior Citizens / PWD:**
- Name: `name`, `full_name`, `beneficiary`
- Birthdate: `birthdate`, `birth_date`, `date_of_birth`, `dob`
- Age: `age`
- Barangay: `barangay`, `address`, `location`
- Amount: `amount`, `amount_received`, `cash`

## 🐛 Troubleshooting

### "Source file not found"
- Check the file path is correct
- Use absolute path if relative path doesn't work

### "Missing required column: 'name'"
- Ensure your CSV/Excel has a name column
- Check column name matches expected names (see Column Mapping)

### "Output file already exists"
- Use `--force` flag to overwrite
- Or specify a different `--output` filename

### Column not detected
- Rename columns in your input file to match expected names
- Or modify `column_mappings` in config.yaml

## 💡 Tips

1. **Always use `--dry-run` first** to validate your data
2. **Use `--verbose`** to see what's happening
3. **Keep consistent column names** across your data files
4. **Use configuration file** for repeated use with same settings
5. **Backup existing files** before using `--force`

## 🤝 Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## 📄 License

This project is open source and available for government use.

## 👨‍💻 Author

Created for efficient government assistance payroll processing.
