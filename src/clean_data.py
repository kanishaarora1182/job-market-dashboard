import json
import pandas as pd
def normalize_location(location):
    if not location:
        return ""

    return str(location).strip()
    
def extract_state_location(location):
    if not location:
        return ""

    loc = str(location).strip()

    # Handle Remote
    if "remote" in loc.lower():
        return "Remote"

    # Take first location if multiple
    if ";" in loc:
        loc = loc.split(";")[0].strip()

    # Handle "or" cases
    if " or " in loc:
        loc = loc.split(" or ")[0].strip()

    # Remove country names
    loc = loc.replace(", USA", "").replace(", United States", "")
    # Remove unwanted prefixes
    loc = loc.replace("(Primary) ", "").strip()

    # Convert full state names to abbreviations
    state_map = {
        "Massachusetts": "MA",
        "California": "CA",
        "New York": "NY",
        "Illinois": "IL",
        "Colorado": "CO",
        "Pennsylvania": "PA",
        "Washington": "WA",
        "Georgia": "GA",
        "Texas": "TX",
        "Florida": "FL",
    }

    for full_state, code in state_map.items():
        loc = loc.replace(f", {full_state}", f", {code}")
    return loc

    # Common remote cases
    if "remote" in loc.lower():
        return "Remote"

    # If multiple locations are given, keep the first one
    if ";" in loc:
        loc = loc.split(";")[0].strip()

    return loc



# Load raw JSON
with open("data/jobs.json", "r", encoding="utf-8") as f:
    data = json.load(f)

jobs = data.get("jobs", [])

cleaned_data = []

for job in jobs:
    source_platform = job.get("source_platform", "greenhouse")
    source_company = job.get("source_company", "")

    if source_platform == "lever":
        cleaned_data.append({
            "job_id": job.get("id"),
            "title": job.get("text", ""),
            "company": source_company,
            "location": job.get("categories", {}).get("location", ""),
            "date_posted": job.get("createdAt", ""),
            "updated_at": job.get("updatedAt", ""),
            "job_url": job.get("hostedUrl", ""),
            "source_platform": source_platform
        })
    else:
        cleaned_data.append({
            "job_id": job.get("id"),
            "title": job.get("title", ""),
            "company": job.get("company_name", "") or source_company,
            "location": normalize_location(job.get("location", {}).get("name", "")),
            "date_posted": job.get("first_published", ""),
            "updated_at": job.get("updated_at", ""),
            "job_url": job.get("absolute_url", ""),
            "source_platform": source_platform
        })

# Convert to DataFrame
df = pd.DataFrame(cleaned_data)

# Create state column FIRST
df["state_location"] = df["location"].apply(extract_state_location)

df = df[
    (
        df["location"].str.contains("USA|United States", regex=True, na=False)
        |
        df["state_location"].str.contains(r", [A-Z]{2}$", regex=True, na=False)
        |
        (df["state_location"] == "Remote")
    )
]
# Remove known non-US leftovers
df = df[~df["state_location"].isin(["London, UK"])]

# Convert date columns
df["date_posted"] = pd.to_datetime(df["date_posted"], errors="coerce", utc=True)
df["updated_at"] = pd.to_datetime(df["updated_at"], errors="coerce", utc=True)
# Keep only last 7 days data
cutoff_date = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=7)
df = df[df["date_posted"] >= cutoff_date]

# Drop rows missing important values
df = df.dropna(subset=["title", "company", "location"])
df = df.reset_index(drop=True)

# Save cleaned CSV
df.to_csv("data/cleaned_jobs.csv", index=False)

print("Cleaned data saved successfully!")
print(df.head())
print("Unique state locations:", sorted(df["state_location"].dropna().unique().tolist())[:50])
print("Total cleaned rows:", len(df))