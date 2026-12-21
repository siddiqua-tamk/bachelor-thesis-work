from api_client import BASE_URL, session

ENDPOINTS = [
    "projects", "work_packages", "users", "memberships", "versions",
    "time_entries", "statuses", "types", "priorities",
    "relations", "queries", "roles", "groups", "principals", "news",
]


def probe(endpoints=ENDPOINTS):
    """Ask each endpoint for 1 record; return the ones that are readable and have data."""
    readable = []
    for endpoint in endpoints:
        params = {"pageSize": 1}
        if endpoint == "work_packages":
            params["filters"] = "[]"  # include closed work packages
        r = session.get(f"{BASE_URL}/{endpoint}", params=params, timeout=30, allow_redirects=False)
        total = r.json().get("total") if r.status_code == 200 else "-"
        print(f"{endpoint:<15} status {r.status_code}   total {total}")
        if r.status_code == 200 and total > 0:
            readable.append(endpoint)
    return readable


if __name__ == "__main__":
    print("\nWill extract:", probe())