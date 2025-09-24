"""
Configuration utilities for JEC Result Analysis package
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any


def get_project_root() -> Path:
    """Get the project root directory."""
    # Start from current file and go up to find project root
    current_path = Path(__file__)
    for parent in current_path.parents:
        if (parent / "pyproject.toml").exists() or (parent / "requirements.txt").exists():
            return parent
    return Path.cwd()


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to config file. If None, uses default config/config.yaml
        
    Returns:
        Dictionary containing configuration settings
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If config file is invalid YAML
    """
    if config_path is None:
        project_root = get_project_root()
        config_path = project_root / "config" / "config.yaml"
    
    config_path = Path(config_path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    try:
        with open(config_path, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
            
        # Resolve relative paths
        config = _resolve_paths(config, config_path.parent.parent)
        
        return config
        
    except yaml.YAMLError as e:
        raise yaml.YAMLError(f"Error parsing configuration file: {e}")


def _resolve_paths(config: Dict[str, Any], base_path: Path) -> Dict[str, Any]:
    """
    Resolve relative paths in configuration to absolute paths.
    
    Args:
        config: Configuration dictionary
        base_path: Base path for resolving relative paths
        
    Returns:
        Configuration with resolved paths
    """
    resolved_config = config.copy()
    
    # Resolve webdriver chromedriver_path
    if 'webdriver' in resolved_config and 'chromedriver_path' in resolved_config['webdriver']:
        driver_path = resolved_config['webdriver']['chromedriver_path']
        if not os.path.isabs(driver_path):
            resolved_config['webdriver']['chromedriver_path'] = str(base_path / driver_path)
    
    # Resolve captcha credentials_file
    if 'captcha' in resolved_config and 'credentials_file' in resolved_config['captcha']:
        creds_file = resolved_config['captcha']['credentials_file']
        if creds_file and not os.path.isabs(creds_file):
            resolved_config['captcha']['credentials_file'] = str(base_path / creds_file)
    
    # Resolve export output_dir
    if 'export' in resolved_config and 'output_dir' in resolved_config['export']:
        output_dir = resolved_config['export']['output_dir']
        if not os.path.isabs(output_dir):
            resolved_config['export']['output_dir'] = str(base_path / output_dir)
    
    return resolved_config


def get_setting(config: Dict[str, Any], key_path: str, default=None):
    """
    Get a nested configuration setting using dot notation.
    
    Args:
        config: Configuration dictionary
        key_path: Dot-separated key path (e.g., 'webdriver.timeout')
        default: Default value if key not found
        
    Returns:
        Configuration value or default
        
    Example:
        >>> config = {'webdriver': {'timeout': 30}}
        >>> get_setting(config, 'webdriver.timeout')
        30
        >>> get_setting(config, 'webdriver.nonexistent', 'default')
        'default'
    """
    keys = key_path.split('.')
    current = config
    
    try:
        for key in keys:
            current = current[key]
        return current
    except (KeyError, TypeError):
        return default