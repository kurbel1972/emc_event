# src/processors/file_processor.py
import os
import logging
import shutil
from datetime import datetime
from typing import Dict

from db.connection import get_collection
from src.parsers.xml_parser import parse_xml_file
from src.config.settings import get_processed_base_dir, get_error_base_dir

logger = logging.getLogger(__name__)


def _ensure_directory(path: str) -> None:
    """
    Ensure that the given directory exists.
    """
    os.makedirs(path, exist_ok=True)


def _move_file(src_path: str, dest_dir: str, logical_name: str) -> str:
    """
    Move the file from src_path to a subdirectory inside dest_dir
    named by logical_name.

    Returns the final destination path.
    """
    _ensure_directory(dest_dir)

    filename = os.path.basename(src_path)
    dest_path = os.path.join(dest_dir, filename)

    # If a file with the same name exists, add a suffix
    if os.path.exists(dest_path):
        base, ext = os.path.splitext(filename)
        counter = 1
        while True:
            alt_name = f"{base}_{counter}{ext}"
            alt_path = os.path.join(dest_dir, alt_name)
            if not os.path.exists(alt_path):
                dest_path = alt_path
                break
            counter += 1

    shutil.move(src_path, dest_path)
    return dest_path


def process_directories(directories: Dict[str, str], default_user: str) -> None:
    """
    Walk over the given directories (values of the dict),
    find XML files and insert parsed documents into MongoDB.

    After processing:
        - if successful: move file to processed directory
        - if error:      move file to error directory
    """
    collection = get_collection()
    processed_base = get_processed_base_dir()
    error_base = get_error_base_dir()

    for directory_path in directories:
        if not os.path.isdir(directory_path):
            logger.warning("Directory does not exist: %s", directory_path)
            continue

        logger.info("Processing directory: %s", directory_path)

        # Processa apenas ficheiros diretamente no diretório, ignora subdiretórios
        for filename in os.listdir(directory_path):
            full_path = os.path.join(directory_path, filename)
            if not os.path.isfile(full_path):
                continue
            if not filename.lower().endswith(".xml"):
                continue

            logger.info("Processing file: %s", full_path)

            try:
                documents = parse_xml_file(full_path)
                if not documents:
                    logger.info("No declarations found in file: %s", full_path)
                    # Move empty/irrelevant XML also to processed, to não ficar a repetir
                    try:
                        dest = _move_file(full_path, processed_base, "")
                        logger.info("Moved empty/irrelevant file to: %s", dest)
                    except Exception as move_exc:
                        logger.exception(
                            "Failed to move empty file %s to processed folder: %s",
                            full_path,
                            move_exc,
                        )
                    continue

                now_utc = datetime.utcnow()

                for doc in documents:
                    # Audit fields
                    doc.setdefault("data_criacao", now_utc)
                    doc.setdefault("user_criacao", default_user)
                    doc.setdefault("data_alteracao", now_utc)
                    doc.setdefault("user_alteracao", default_user)

                collection.insert_many(documents)
                logger.info(
                    "Inserted %d document(s) from file: %s",
                    len(documents),
                    full_path,
                )

                # If everything went OK, move to processed folder
                try:
                    dest = _move_file(full_path, processed_base, "")
                    logger.info("Moved processed file to: %s", dest)
                except Exception as move_exc:
                    logger.exception(
                        "Failed to move processed file %s to processed folder: %s",
                        full_path,
                        move_exc,
                    )

            except Exception as exc:
                logger.exception("Error processing file %s: %s", full_path, exc)

                # On error, try to move file to error folder
                try:
                    dest = _move_file(full_path, error_base, "")
                    logger.info("Moved errored file to: %s", dest)
                except Exception as move_exc:
                    logger.exception(
                        "Failed to move errored file %s to error folder: %s",
                        full_path,
                        move_exc,
                    )
