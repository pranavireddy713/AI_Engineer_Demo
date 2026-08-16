import feedparser
import csv
from datetime import datetime, timezone, timedelta


NEWS_SOURCES = {

    "TechCrunch AI":
        "https://techcrunch.com/category/artificial-intelligence/feed/",

    "Google Blog":
        "https://blog.google/feed/",

    "OpenAI":
        "https://openai.com/news/rss.xml",

    "VentureBeat":
        "https://venturebeat.com/feed/",

    "The Verge":
        "https://www.theverge.com/rss/index.xml"
}


def parse_date(entry):

    if hasattr(entry, "published_parsed"):
        if entry.published_parsed:

            return datetime(
                *entry.published_parsed[:6],
                tzinfo=timezone.utc
            )

    if hasattr(entry, "updated_parsed"):
        if entry.updated_parsed:

            return datetime(
                *entry.updated_parsed[:6],
                tzinfo=timezone.utc
            )

    return None


def is_fresh(date):

    if not date:
        return False

    now = datetime.now(timezone.utc)

    age = now - date

    return (
        timedelta(0)
        <= age
        <= timedelta(hours=24)
    )


def collect_source(source_name, rss_url):

    print()
    print("Checking:", source_name)

    feed = feedparser.parse(rss_url)

    print(
        "Articles found:",
        len(feed.entries)
    )

    results = []

    for entry in feed.entries:

        date = parse_date(entry)

        if not is_fresh(date):
            continue

        results.append({

            "schemaVersion": "1.0",

            "recordType": "NEWS",

            "source_name": source_name,

            "source_url": entry.get(
                "link",
                ""
            ),

            "title": entry.get(
                "title",
                ""
            ),

            "published_date": date.isoformat(),

            "content": entry.get(
                "summary",
                ""
            )
        })

    print(
        "Fresh articles:",
        len(results)
    )

    return results


def remove_duplicates(news):

    seen = set()

    unique = []

    for article in news:

        url = article["source_url"]

        if not url:
            continue

        if url in seen:
            continue

        seen.add(url)

        unique.append(article)

    return unique


def main():

    all_news = []

    for source_name, rss_url in NEWS_SOURCES.items():

        try:

            results = collect_source(
                source_name,
                rss_url
            )

            all_news.extend(results)

        except Exception as error:

            print(
                "ERROR:",
                source_name,
                error
            )

    all_news = remove_duplicates(
        all_news
    )

    filename = "data/output/news.csv"

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        fieldnames = [

            "schemaVersion",

            "recordType",

            "source_name",

            "source_url",

            "title",

            "published_date",

            "content"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(
            all_news
        )

    print()
    print("==============================")
    print("NEWS COLLECTION COMPLETE")
    print("==============================")
    print(
        "Total unique fresh news:",
        len(all_news)
    )
    print(
        "Saved:",
        filename
    )


if __name__ == "__main__":

    main()