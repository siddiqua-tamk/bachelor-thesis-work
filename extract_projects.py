#This is the first implementation of actual data extraction.
import os
import json
from pathlib import Path

import requests
from dotenv import load_dotenv

# Load credentials
load_dotenv(".env", override=True)

api_url = os.environ["OPENPROJECT_API_URL"].rstrip("/")

# Use the same authentication provided by Knobbi
headers = {
    "CF-Access-Client-Id": os.environ["CF_ACCESS_CLIENT_ID"],
    "CF-Access-Client-Secret": os.environ["CF_ACCESS_CLIENT_SECRET"],
}

auth = ("apikey", os.environ["OPENPROJECT_API_TOKEN"])

# Retrieve project data
response = requests.get(
    api_url,
    headers=headers,
    auth=auth,
    timeout=15,
    allow_redirects=False,
)

# Check response
if response.status_code != 200:
    raise RuntimeError(
        f"Expected HTTP 200, got {response.status_code}"
    )

# Convert response into a Python dictionary
data = response.json()

# Extract project records
projects = data["_embedded"]["elements"]

# Display extraction results
print("Total available projects:", data.get("total"))
print("Projects extracted:", len(projects))

# Create output directory
output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

# Define output file
file_path = output_dir / "projects.json"

# Write project records to JSON
with file_path.open("w", encoding="utf-8") as file:
    json.dump(projects, file, indent=4, ensure_ascii=False)

print("JSON file saved:", file_path)
