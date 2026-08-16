import csv
import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("GITHUB_TOKEN")

headers = {
    "Accept": "application/vnd.github+json"
}

if TOKEN:
    headers["Authorization"] = f"Bearer {TOKEN}"


def find_github_url(title):
    query = requests.utils.quote(title)

    url = f"https://api.github.com/search/repositories?q={query}"

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    if response.status_code != 200:
        return ""

    data = response.json()

    items = data.get("items", [])

    if not items:
        return ""

    # Take the most relevant GitHub repository returned
    return items[0]["html_url"]


def get_stars(github_url):

    if not github_url:
        return ""

    match = re.search(
        r"github\.com/([^/]+)/([^/]+)",
        github_url
    )

    if not match:
        return ""

    owner = match.group(1)
    repo = match.group(2)

    url = f"https://api.github.com/repos/{owner}/{repo}"

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    if response.status_code != 200:
        return ""

    data = response.json()

    return data.get("stargazers_count", "")


def main():

    input_file = "data/output/research_papers.csv"
    output_file = "data/output/research_papers_final.csv"

    with open(
        input_file,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)
        papers = list(reader)

    print("Total papers:", len(papers))

    for number, paper in enumerate(papers, start=1):

        title = paper["title"]

        print(
            f"{number}/{len(papers)} - {title[:70]}"
        )

        github_url = find_github_url(title)

        if github_url:

            stars = get_stars(github_url)

            paper["github_url"] = github_url
            paper["github_stars"] = stars

        else:

            paper["github_url"] = ""
            paper["github_stars"] = ""

    fieldnames = [
        "title",
        "authors",
        "paper_url",
        "github_url",
        "github_stars",
        "published_date"
    ]

    with open(
        output_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(papers)

    print("\nFinished!")
    print("Saved:", output_file)


if __name__ == "__main__":
    main()