
import os
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv(".env", override=True)

# Get the complete projects endpoint
api_url = os.environ["OPENPROJECT_API_URL"].rstrip("/")

# Check HTTPS
if urlsplit(api_url).scheme != "https":
    raise ValueError("HTTPS is required.")

# Check the request path
print("Request path:", urlsplit(api_url).path)

# Send authenticated request
response = requests.get(
    api_url,
    headers={
        "CF-Access-Client-Id": os.environ["CF_ACCESS_CLIENT_ID"],
        "CF-Access-Client-Secret": os.environ["CF_ACCESS_CLIENT_SECRET"],
    },
    auth=("apikey", os.environ["OPENPROJECT_API_TOKEN"]),
    timeout=15,
    allow_redirects=False,
)

# Debugging information
print("Status code:", response.status_code)
print("Content type:", response.headers.get("Content-Type"))
print("Cloudflare Ray ID:", response.headers.get("CF-Ray"))

# Handle unsuccessful requests
if response.status_code != 200:
    try:
        error_data = response.json()
        print("Error identifier:", error_data.get("errorIdentifier"))

    except ValueError:
        print("Response is not JSON.")

    raise RuntimeError(
        f"Expected HTTP 200, got {response.status_code}"
    )

# Read project data
data = response.json()

# Display results without exposing company records
print("Connection successful!")
print("Response type:", data.get("_type"))
print("Total projects:", data.get("total"))
print("Projects in current page:", data.get("count"))
