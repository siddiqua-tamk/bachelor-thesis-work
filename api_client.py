
import os
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env", override=True)

projects_url = os.environ["OPENPROJECT_API_URL"].rstrip("/")

if not projects_url.endswith("/api/v3/projects"):
    raise ValueError("Invalid projects endpoint.")

# Derive the base URL to reuse it for different endpoints.
BASE_URL = projects_url.rsplit("/", 1)[0]
source = urlsplit(BASE_URL)

if source.scheme != "https" or source.netloc != "nathan-openproject.knobbi.eu":
    raise ValueError("Invalid API host.")

session = requests.Session()

# Cloudflare and OpenProject authentication
session.headers.update({
    "CF-Access-Client-Id": os.environ["CF_ACCESS_CLIENT_ID"],
    "CF-Access-Client-Secret": os.environ["CF_ACCESS_CLIENT_SECRET"],
})

session.auth = ("apikey", os.environ["OPENPROJECT_API_TOKEN"])


def get_data(url, params=None):
    """Send an authenticated GET request."""
    target = urlsplit(url)

    # Prevent sending credentials to an external host.
    if (target.scheme, target.netloc) != (source.scheme, source.netloc):
        raise ValueError("Invalid API host.")

    response = session.get(
        url,
        params=params,
        timeout=30,
        allow_redirects=False,
    )

    if response.status_code != 200:
        raise RuntimeError(f"{target.path}: HTTP {response.status_code}")

    return response.json()


def fetch_all(endpoint):
    """Fetch records from all available pages."""
    url = f"{BASE_URL}/{endpoint}"
    params = {"pageSize": 100, "offset": 1}

    if endpoint == "work_packages":
        params["filters"] = "[]"

    records = []
    visited = set()

    while url:
        if url in visited:
            raise RuntimeError("Pagination loop detected.")

        visited.add(url)

        data = get_data(url, params)
        records.extend(data["_embedded"]["elements"])

        print(f"{endpoint}: {len(records)} records collected")

        links = data.get("_links", {})
        next_page = (
            links.get("nextByOffset", {}).get("href")
            or links.get("nextByCursor", {}).get("href")
        )

        url = urljoin(url, next_page) if next_page else None
        params = None

    # Check whether all records have been collected.
    total = data.get("total")

    if total is not None and len(records) != total:
        raise RuntimeError(f"Expected {total} records, got {len(records)}.")

    ids = [record["id"] for record in records]

    if len(ids) != len(set(ids)):
        raise RuntimeError("Duplicate record IDs found.")

    return records
