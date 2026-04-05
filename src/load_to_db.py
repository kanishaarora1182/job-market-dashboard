import pandas as pd
import sqlite3

# Load cleaned CSV
df = pd.read_csv("data/cleaned_jobs.csv")

# Connect to SQLite database (creates file if it doesn't exist)
conn = sqlite3.connect("data/jobs.db")

# Load DataFrame into SQL table
df.to_sql("jobs", conn, if_exists="replace", index=False)

print("Data loaded into SQLite successfully!")

# Run a sample query
query = """
SELECT company, COUNT(*) as total_jobs
FROM jobs
GROUP BY company
ORDER BY total_jobs DESC;
"""

result = pd.read_sql_query(query, conn)
print(result)

conn.close()