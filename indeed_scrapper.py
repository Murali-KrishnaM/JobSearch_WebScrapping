import requests
import pandas as pd
from bs4 import BeautifulSoup
import time



#APIFY_TOKEN = "My API token"
#ACTOR_ID = "my ID"

if True:
    APIFY_TOKEN = "apify_api_n795e7aQ0sxOu4dBGvIfVIj5NKJsu93HoRmn"
    ACTOR_ID = "hMvNSpz3JnHgl5jkh"




# ask user for the job they want to search
job_title = input("Enter job title: ")
max_results = int(input("Enter maximum number of results to fetch: ")) - 1





# trigger the Apify actor run (starts a new scraper job)
url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs?token={APIFY_TOKEN}"
payload = {
    "startUrls": [{"url": f"https://www.indeed.com/jobs?q={job_title}"}],
    "maxResults": max_results  # request limit from Apify side too
}
response = requests.post(url, json=payload)
run_data = response.json()
run_id = run_data["data"]["id"]



# check status & dataset
status_url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs/{run_id}?token={APIFY_TOKEN}"

print("\n⏳ Fetching jobs... Please wait.\n")

dataset_id = None
data = []



while True:
    status_response = requests.get(status_url).json()
    dataset_id = status_response["data"]["defaultDatasetId"]

    # fetch partial results
    dataset_url = f"https://api.apify.com/v2/datasets/{dataset_id}/items?format=json&token={APIFY_TOKEN}"
    data = requests.get(dataset_url).json()

    if len(data) >= max_results:
        print(f"✅ Got {max_results+1} results, stopping early.")
        data = data[:max_results]
        break

    status = status_response["data"]["status"]
    if status in ["SUCCEEDED", "FAILED", "ABORTED"]:
        print(f"⚠️ Job ended with status: {status}")
        break

    print(f"...{len(data)} results so far, still fetching...")
    time.sleep(5)

# clean and save
cleaned = []
for job in data:
    desc_html = job.get("descriptionHTML", "")
    soup = BeautifulSoup(desc_html, "html.parser")
    desc_text = soup.get_text(" ", strip=True)

    cleaned.append({
        "Job Title": job.get("positionName"),
        "Company": job.get("company"),
        "Location": job.get("location"),
        "Salary": job.get("salary"),
        "Job Type": ", ".join(job.get("jobType", [])) if job.get("jobType") else "",
        "Rating": job.get("rating"),
        "Reviews": job.get("reviewsCount"),
        "Posted": job.get("postedAt"),
        "Apply Link": job.get("externalApplyLink") or job.get("url"),
        "Description": desc_text
    })

df = pd.DataFrame(cleaned)
df.to_excel(f"{job_title}_cleaned_jobs.xlsx", index=False)
print(f"\n💾 Saved cleaned jobs to {job_title}_cleaned_jobs.xlsx")
