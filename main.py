from datetime import datetime

import requests

URL = "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/.github/scripts/listings.json"
TERM = "Summer 2027"
CATEGORIES = [
    "Software",
    "Software Engineering",
    "AI/ML/Data",
    "Data Science, AI & Machine Learning",
]


def is_in_us(location):
    return not location.endswith(("Canada", "UK", "United Kingdom"))


def open_to_bachelors(job):
    degrees = job.get("degrees") or []
    return not degrees or any("Bachelor" in degree for degree in degrees)


def get_postings():
    response = requests.get(URL, timeout=60)
    response.raise_for_status()

    matches = []
    for job in response.json():
        if not job["active"] or not job["is_visible"]:
            continue
        if TERM not in job.get("terms", []):
            continue
        if job.get("category") not in CATEGORIES:
            continue
        if not any(is_in_us(location) for location in job["locations"]):
            continue
        if not open_to_bachelors(job):
            continue
        matches.append(job)

    matches.sort(key=lambda job: job["date_posted"], reverse=True)
    return matches


if __name__ == "__main__":
    postings = get_postings()
    print(f"Found {len(postings)} open {TERM} internships\n")

    for job in postings[:10]:
        posted = datetime.fromtimestamp(job["date_posted"]).strftime("%b %d")
        print(f"{posted} | {job['company_name']} | {job['title']}")
        print(f"  {', '.join(job['locations'])}")
        print(f"  {job['url']}\n")