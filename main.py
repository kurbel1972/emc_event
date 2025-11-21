# main.py
import logging

from dotenv import load_dotenv

from db.connection import init_collection
from src.pending.pending import process_pending_records
from src.config.settings import get_directories_config, get_app_user
from src.processors.file_processor import process_directories

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)


def main() -> None:
    """
    Main entry point of the application.
    """
    load_dotenv()

    # Initialize MongoDB collection (indexes, etc.)
    init_collection()

    # Load configuration
    directories = get_directories_config()
    app_user = get_app_user()

    # Process XML files and insert into MongoDB
    process_directories(directories, default_user=app_user)

    # Second phase: process pending records
    process_pending_records()

if __name__ == "__main__":
    main()
