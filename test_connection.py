
import os
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

load_dotenv(".env", override=True)

url = os.environ["OPENPROJECT_API_URL"].rstrip("/")

if urlsplit(url).scheme != "https":
    raise ValueError("HTTPS is required.")

# Cloudflare service token
headers = {
    "CF-Access-Client-Id": os.environ["CF_ACCESS_CLIENT_ID"],
    "CF-Access-Client-Secret": os.environ["CF_ACCESS_CLIENT_SECRET"],
}

auth = ("apikey", os.environ["OPENPROJECT_API_TOKEN"])

response = requests.get(
    url,
    headers=headers,
    auth=auth,
    timeout=15,
    allow_redirects=False,
)

print("Request path:", urlsplit(url).path)
print("Status code:", response.status_code)
print("Content type:", response.headers.get("Content-Type"))
print("Cloudflare Ray ID:", response.headers.get("CF-Ray"))

if response.status_code != 200:
    raise RuntimeError(f"Connection failed: HTTP {response.status_code}")

data = response.json()

print("Connection successful!")
print("Response type:", data.get("_type"))
print("Total projects:", data.get("total"))
print("Projects in current page:", data.get("count"))
