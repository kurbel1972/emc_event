# src/config/settings.py
import os
from typing import Dict

from dotenv import load_dotenv

load_dotenv()


def get_directories_config() -> Dict[str, str]:
    """
    Retorna uma lista de diretórios definidos em XML_BASE_DIR.
    Suporta múltiplos diretórios separados por ; ou ,
    """
    raw_dirs = os.getenv("XML_BASE_DIR")
    return [p.strip() for p in raw_dirs.replace(",", ";").split(";") if p.strip()]


def get_app_user() -> str:
    """
    Return the application username used in audit fields.
    """
    return os.getenv("APP_USERNAME", "system")


def get_processed_base_dir() -> str:
    """
    Base directory where successfully processed files will be moved.
    """
    return os.getenv("XML_PROCESSED_DIR")


def get_error_base_dir() -> str:
    """
    Base directory where files that failed processing will be moved.
    """
    return os.getenv("XML_ERROR_DIR")
