"""
Logging utilities for JEC Result Analysis package
"""

import logging
import logging.config
import os
import yaml
from pathlib import Path
from .config import get_project_root


def setup_logging(config_path: str = None, default_level: int = logging.INFO) -> None:
    """
    Setup logging configuration.
    
    Args:
        config_path: Path to logging config file. If None, uses config/logging.yaml
        default_level: Default logging level if config file not found
    """
    if config_path is None:
        project_root = get_project_root()
        config_path = project_root / "config" / "logging.yaml"
    
    config_path = Path(config_path)
    
    # Create logs directory if it doesn't exist
    logs_dir = get_project_root() / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    if config_path.exists():
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
            
            # Update file paths to be absolute
            config = _resolve_log_paths(config, get_project_root())
            
            logging.config.dictConfig(config)
            
        except Exception as e:
            print(f"Error loading logging configuration: {e}")
            print("Using default logging configuration")
            _setup_default_logging(default_level)
    else:
        print(f"Logging config file not found: {config_path}")
        print("Using default logging configuration")
        _setup_default_logging(default_level)


def _resolve_log_paths(config: dict, project_root: Path) -> dict:
    """
    Resolve relative log file paths to absolute paths.
    
    Args:
        config: Logging configuration dictionary
        project_root: Project root path
        
    Returns:
        Updated configuration with absolute paths
    """
    resolved_config = config.copy()
    
    if 'handlers' in resolved_config:
        for handler_name, handler_config in resolved_config['handlers'].items():
            if 'filename' in handler_config:
                filename = handler_config['filename']
                if not os.path.isabs(filename):
                    resolved_config['handlers'][handler_name]['filename'] = str(
                        project_root / filename
                    )
    
    return resolved_config


def _setup_default_logging(level: int) -> None:
    """
    Setup default logging configuration.
    
    Args:
        level: Default logging level
    """
    # Create logs directory
    logs_dir = get_project_root() / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(logs_dir / 'jec_scraper.log', encoding='utf-8')
        ]
    )


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def log_function_call(logger: logging.Logger):
    """
    Decorator to log function calls.
    
    Args:
        logger: Logger instance to use
        
    Example:
        >>> logger = get_logger(__name__)
        >>> @log_function_call(logger)
        ... def my_function(arg1, arg2):
        ...     return arg1 + arg2
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            logger.debug(f"Calling {func.__name__} with args={args}, kwargs={kwargs}")
            try:
                result = func(*args, **kwargs)
                logger.debug(f"{func.__name__} completed successfully")
                return result
            except Exception as e:
                logger.error(f"Error in {func.__name__}: {e}")
                raise
        return wrapper
    return decorator