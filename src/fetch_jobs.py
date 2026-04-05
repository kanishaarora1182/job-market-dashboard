import requests
import json
import os

# Add company tokens here
COMPANIES = [
    "stripe",
    "airbnb",
    "reddit",
    "coinbase",
    "datadog",
    "robinhood",
    "instacart",
    "hubspot"
]
LEVER_COMPANIES = [
    "plaid"
]

def fetch_jobs_for_company(company):
    url = f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()

    jobs = data.get("jobs", [])
    return jobs

def fetch_jobs_for_lever_company(company):
    url = f"https://api.lever.co/v0/postings/{company}?mode=json"
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    jobs = response.json()
    return jobs

def fetch_all_jobs():
    all_jobs = []

    # Fetch Greenhouse jobs
    for company in COMPANIES:
        try:
            jobs = fetch_jobs_for_company(company)
            print(f"Fetched {len(jobs)} jobs from Greenhouse: {company}")

            for job in jobs:
                job["source_company"] = company
                job["source_platform"] = "greenhouse"
                all_jobs.append(job)

        except Exception as e:
            print(f"Error fetching Greenhouse jobs for {company}: {e}")

    # Fetch Lever jobs
    for company in LEVER_COMPANIES:
        try:
            jobs = fetch_jobs_for_lever_company(company)
            print(f"Fetched {len(jobs)} jobs from Lever: {company}")

            for job in jobs:
                job["source_company"] = company
                job["source_platform"] = "lever"
                all_jobs.append(job)

        except Exception as e:
            print(f"Error fetching Lever jobs for {company}: {e}")
    
        return {"jobs": all_jobs}

def save_data(data):
    if not os.path.exists("data"):
        os.makedirs("data")

    with open("data/jobs.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

if __name__ == "__main__":
    jobs_data = fetch_all_jobs()
    save_data(jobs_data)
    print(f"Total jobs saved: {len(jobs_data['jobs'])}")