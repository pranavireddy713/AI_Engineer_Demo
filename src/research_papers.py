import feedparser
import csv
import os


def collect_papers(max_results=1000):

    url = (
        "https://export.arxiv.org/api/query?"
        "search_query=cat:cs.AI"
        "&start=0"
        f"&max_results={max_results}"
        "&sortBy=submittedDate"
        "&sortOrder=descending"
    )

    print("Connecting to arXiv...")

    feed = feedparser.parse(url)

    papers = []

    for entry in feed.entries:

        authors = [
            author.name
            for author in entry.authors
        ]

        paper = {
            "title": entry.title.replace("\n", " ").strip(),
            "authors": ", ".join(authors),
            "paper_url": entry.link,
            "github_url": "",
            "github_stars": "",
            "published_date": entry.published
        }

        papers.append(paper)

    print(f"Collected {len(papers)} papers")

    return papers


def save_papers(papers):

    os.makedirs("data/output", exist_ok=True)

    filename = "data/output/research_papers.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [
            "title",
            "authors",
            "paper_url",
            "github_url",
            "github_stars",
            "published_date"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(papers)

    print(f"Saved to {filename}")


if __name__ == "__main__":

    papers = collect_papers(1000)

    save_papers(papers)