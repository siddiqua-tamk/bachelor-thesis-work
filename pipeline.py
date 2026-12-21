import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from api_client import fetch_all, session
from s3_upload import upload_json

ENDPOINTS = ["projects", "work_packages"]


def save_json(records, filename, output_dir):
    """Save extracted records to a JSON file."""

    file_path = output_dir / filename
    temp_path = file_path.with_suffix(".json.tmp")

    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)

    temp_path.replace(file_path)
    print(f"JSON file saved: {file_path}")
    return file_path


def run_pipeline(upload=True):
    """Extract every endpoint, save locally, upload to S3, return a summary."""

    print("Starting OpenProject extraction pipeline")

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_id = f"{timestamp}_{uuid4().hex[:8]}"

    output_dir = Path("data/raw") / run_id
    output_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    try:
        for endpoint in ENDPOINTS:
            records = fetch_all(endpoint)  # raises if count != total or IDs repeat
            path = save_json(records, f"{endpoint}.json", output_dir)
            summary.append({
                "endpoint": f"/api/v3/{endpoint}",
                "records": len(records),
                "local_path": str(path),
            })
    finally:
        session.close()

    if upload:
        for row in summary:
            row["s3_uri"] = upload_json(Path(row["local_path"]), run_id)

    print("\n--- Extraction Summary ---")
    for row in summary:
        print(f"{row['endpoint']}: {row['records']} records -> {row.get('s3_uri', row['local_path'])}")
    print("Total records:", sum(r["records"] for r in summary))
    print("Run ID:", run_id)
    print("Pipeline completed successfully!")

    return run_id, summary


if __name__ == "__main__":
    run_pipeline()
