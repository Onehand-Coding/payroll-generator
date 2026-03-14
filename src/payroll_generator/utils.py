"""
Utility functions for the payroll generator
"""
from pathlib import Path
from typing import Optional


def find_project_root(marker_file: str = "pyproject.toml") -> Path:
    """
    Finds the project root directory by looking for a marker file (default: pyproject.toml)
    
    Args:
        marker_file: Name of the file that indicates project root (default: pyproject.toml)
        
    Returns:
        Path to the project root directory
        
    Raises:
        FileNotFoundError: If the marker file is not found in the current directory or any parent
    """
    current_dir = Path(__file__).resolve().parent.parent  # Go up two levels from utils
    while current_dir != current_dir.parent:
        if (current_dir / marker_file).exists():
            return current_dir
        current_dir = current_dir.parent
    raise FileNotFoundError(f"Project root ({marker_file}) not found.")


def get_input_path(filename: str) -> Path:
    """
    Get the path to a file in the input directory
    
    Args:
        filename: Name of the file in the input directory
        
    Returns:
        Path object pointing to the file in the input directory
    """
    root = find_project_root()
    input_dir = root / "data" / "inputs"
    return input_dir / filename


def get_output_path(filename: str) -> Path:
    """
    Get the path to a file in the output directory
    
    Args:
        filename: Name of the file in the output directory
        
    Returns:
        Path object pointing to the file in the output directory
    """
    root = find_project_root()
    output_dir = root / "data" / "outputs"
    return output_dir / filename


def get_config_path(filename: str) -> Path:
    """
    Get the path to a file in the config directory
    
    Args:
        filename: Name of the file in the config directory
        
    Returns:
        Path object pointing to the file in the config directory
    """
    root = find_project_root()
    config_dir = root / "configs"
    return config_dir / filename