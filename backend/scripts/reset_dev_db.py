"""Development-only script to reset the local SQLite database and uploaded storage."""
import argparse
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.services.career_catalog import seed_career_catalog


def main() -> None:
    parser = argparse.ArgumentParser(
        description="WARNING: Deletes all local development SQLite data and uploaded documents."
    )
    parser.add_argument(
        "--yes-delete-local-data",
        action="store_true",
        help="Confirm deletion of local SQLite database and stored documents.",
    )
    args = parser.parse_args()

    settings = get_settings()
    if settings.ENVIRONMENT == "production":
        print("ERROR: Refusing to reset database when ENVIRONMENT=production.")
        sys.exit(1)

    if not args.yes_delete_local_data:
        print("WARNING: This operation permanently deletes local development data.")
        print("Re-run with --yes-delete-local-data to proceed.")
        sys.exit(1)

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    storage_dir = settings.resolved_storage_path
    if storage_dir.exists():
        for child in storage_dir.iterdir():
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                shutil.rmtree(child)

    db = SessionLocal()
    try:
        seed_career_catalog(db)
    finally:
        db.close()

    print("Local development database reset and re-seeded successfully.")


if __name__ == "__main__":
    main()
