
import os
from pathlib import Path
from urllib.parse import urlsplit, urljoin

import requests
from dotenv import load_dotenv

# Load credentials
load_dotenv(
    Path(__file__).resolve().parent / ".env",
    override=True
)

# Get the existing projects endpoint
projects_url = os.environ["OPENPROJECT_API_URL"].rstrip("/")

# Derive the API base URL from the projects endpoint
if not projects_url.endswith("/api/v3/projects"):
    raise ValueError("Unexpected projects endpoint.")

BASE_URL = projects_url.rsplit("/", 1)[0]

# Verify the company hostname and HTTPS
source = urlsplit(BASE_URL)

if (
    source.scheme != "https"
    or source.netloc != "nathan-openproject.knobbi.eu"
):
    raise ValueError("Unexpected API host.")

# Create a reusable session
session = requests.Session()

# Configure Cloudflare authentication
session.headers.update({
    "CF-Access-Client-Id": os.environ["CF_ACCESS_CLIENT_ID"],
    "CF-Access-Client-Secret": os.environ["CF_ACCESS_CLIENT_SECRET"],
})

# Configure OpenProject authentication
session.auth = (
    "apikey",
    os.environ["OPENPROJECT_API_TOKEN"]
)


def get_data(url, params=None):
    """Send an authenticated API request."""

    target = urlsplit(url)

    # Prevent credentials reaching another host
    if (target.scheme, target.netloc) != (
        source.scheme, source.netloc
    ):
        raise ValueError("Unexpected API host.")

    response = session.get(
        url,
        params=params,
        timeout=30,
        allow_redirects=False
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"{target.path}: HTTP {response.status_code}"
        )

    return response.json()


def fetch_all(endpoint):
    """Retrieve all pages from an API collection."""

    url = f"{BASE_URL}/{endpoint}"

    params = {
        "pageSize": 100,
        "offset": 1
    }

    # Include work packages without default filters
    if endpoint == "work_packages":
        params["filters"] = "[]"

    all_records = []
    visited = set()

    while url:

        if url in visited:
            raise RuntimeError("Pagination loop detected.")

        visited.add(url)

        data = get_data(url, params)

        records = data["_embedded"]["elements"]
        all_records.extend(records)

        print(
            f"{endpoint}: {len(all_records)} records collected"
        )

        # Retrieve the next page link
        links = data.get("_links", {})

        next_page = (
            links.get("nextByOffset", {}).get("href")
            or links.get("nextByCursor", {}).get("href")
        )

        if next_page:
            url = urljoin(url, next_page)
        else:
            url = None

        params = None

    # Validate completeness
    total = data.get("total")

    if total is not None and len(all_records) != total:
        raise RuntimeError(
            f"Record count mismatch: "
            f"expected {total}, got {len(all_records)}"
        )

    # Check duplicate records
    ids = [record["id"] for record in all_records]

    if len(ids) != len(set(ids)):
        raise RuntimeError("Duplicate record IDs detected.")

    return all_records
