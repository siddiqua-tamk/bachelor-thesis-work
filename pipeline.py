
import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from api_client import fetch_all, session


def save_json(records, filename, output_dir):
    """Save extracted records to a JSON file."""

    file_path = output_dir / filename
    temp_path = file_path.with_suffix(".json.tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            indent=4,
            ensure_ascii=False
        )

    temp_path.replace(file_path)

    print(f"JSON file saved: {file_path}")

    return file_path


def run_pipeline():
    """Execute the complete extraction process."""

    print("Starting OpenProject extraction pipeline")

    # Generate a unique run ID
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    run_id = f"{timestamp}_{uuid4().hex[:8]}"

    # Create output directory
    output_dir = Path("data/raw") / run_id
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        # Extract projects
        projects = fetch_all("projects")

        save_json(
            projects,
            "projects.json",
            output_dir
        )

        # Extract work packages
        work_packages = fetch_all("work_packages")

        save_json(
            work_packages,
            "work_packages.json",
            output_dir
        )

        # Display execution summary
        print("\n--- Extraction Summary ---")
        print("Projects:", len(projects))
        print("Work packages:", len(work_packages))
        print("Total records:", len(projects) + len(work_packages))
        print("Output directory:", output_dir)
        print("Pipeline completed successfully!")

    finally:
        session.close()


if __name__ == "__main__":
    run_pipeline()
