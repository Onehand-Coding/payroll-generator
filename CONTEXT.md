# Payroll Generator - Project Context

## What is this project?

Automated payroll document generation tool for government assistance programs (Philippines). Generates formatted Excel payroll documents from CSV/Excel data sources with:
- Support for College Students, Senior Citizens, and PWD (Persons with Disabilities) payroll types
- Auto-detection of payroll type
- Customizable signatories
- Split by barangay feature

## Improvements Made

### Bug Fixes
- Fixed amount formatting (removed broken `.replace(",", ", ")`)
- Fixed `to_file()` crash when config directories not relative to root
- Fixed logging format string issue with commas

### Code Quality
- Added logging module (`logging_config.py`) replacing all print() statements
- Added type hints to ExcelWriter and core modules
- Extracted magic numbers to `LayoutConstants` class
- Added `__main__.py` for `python -m payroll_generator` support
- Fixed duplicate `find_project_root()` - utils.py is now deprecated (unused)
- Ran ruff linting and fixed all issues

### Documentation
- Fixed README to reflect actual project structure and CLI commands
- Changed `generate_payroll.py` references to `python -m payroll_generator`

### Organization
- Moved scattered .xlsx files from project root to `data/outputs/`
- Updated pyproject.toml description

### Testing
- Created comprehensive test suite (26 tests covering config, data_loader, generator)
- All tests pass

## Files Modified

- `src/payroll_generator/main.py` - rewrote with logging
- `src/payroll_generator/core/excel_writer.py` - added types, LayoutConstants
- `src/payroll_generator/core/config.py` - fixed to_file()
- `src/payroll_generator/logging_config.py` - new file
- `src/payroll_generator/__main__.py` - new file
- `README.md` - updated
- `pyproject.toml` - updated description
- `tests/test_config.py` - new
- `tests/test_data_loader.py` - new
- `tests/test_generator.py` - new

## Commands to Run

```bash
# Install dependencies
uv sync
uv add --dev pytest pytest-mock ruff

# Run tests
uv run pytest tests/ -v

# Run linting
uv run ruff check src/

# Generate payroll
uv run python -m payroll_generator --source data/sample/college_sample.csv --output output.xlsx
```
