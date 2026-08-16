import requests
import csv
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed


# Put the real Greenhouse board token here
BOARD_TOKEN = "anthropic"

BASE_URL = f"https://boards-api.greenhouse.io/v1/boards/{BOARD_TOKEN}/jobs"


def get_jobs():

    response = requests.get(
        BASE_URL,
        params={"content": "true"},
        timeout=30
    )

    print("Status:", response.status_code)

    if response.status_code != 200:
        print("Could not access job board.")
        return []

    return response.json().get("jobs", [])


def get_job_details(job_id):

    url = f"{BASE_URL}/{job_id}"

    response = requests.get(
        url,
        timeout=30
    )

    if response.status_code != 200:
        return None

    return response.json()


def is_fresh(first_published):

    if not first_published:
        return False

    try:
        published = datetime.fromisoformat(
            first_published.replace("Z", "+00:00")
        )

        now = datetime.now(timezone.utc)

        age = now - published

        return timedelta(0) <= age <= timedelta(hours=24)

    except Exception:
        return False

def save_jobs(jobs):

    rows = []

    def process_job(job):

        details = get_job_details(job["id"])

        if not details:
            return None

        first_published = details.get("first_published", "")

        # Keep ONLY jobs published during the last 24 hours
        if not is_fresh(first_published):
            return None

        location = details.get("location", {})

        location_name = location.get(
            "name",
            ""
        )

        return {
            "schemaVersion": "1.0",
            "recordType": "JOB",
            "company": details.get(
                "company_name",
                ""
            ),
            "title": details.get(
                "title",
                ""
            ),
            "date": first_published,
            "is_remote": (
                "remote" in location_name.lower()
            ),
            "role_family": "",
            "source_url": details.get(
                "absolute_url",
                ""
            )
        }

    # Check multiple jobs at the same time
    with ThreadPoolExecutor(max_workers=5) as executor:

        futures = [
            executor.submit(process_job, job)
            for job in jobs
        ]

        for future in as_completed(futures):

            try:
                result = future.result()

                if result:
                    rows.append(result)

            except Exception as e:
                print("Job error:", e)

    print("Fresh jobs:", len(rows))
    filename = "data/output/jobs.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "schemaVersion",
            "recordType",
            "company",
            "title",
            "date",
            "is_remote",
            "role_family",
            "source_url"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)

    print()
    print("==============================")
    print("FRESH JOBS COMPLETE")
    print("==============================")
    print("Fresh jobs:", len(rows))
    print("Saved:", filename)


if __name__ == "__main__":

    jobs = get_jobs()

    print("Jobs found:", len(jobs))

    save_jobs(jobs)