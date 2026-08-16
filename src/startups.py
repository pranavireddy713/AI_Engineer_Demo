import asyncio
import csv
from datetime import datetime, timezone
from playwright.async_api import async_playwright


YC_URL = "https://www.ycombinator.com/companies/industry/ai"


async def collect_startups():

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page()

        print("Opening Y Combinator AI directory...")

        await page.goto(
            YC_URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(3000)

        # Scroll to load more companies
        for i in range(40):

            await page.evaluate(
                "window.scrollTo(0, document.body.scrollHeight)"
            )

            await page.wait_for_timeout(1500)

            print(f"Loading companies... {i + 1}/40")

        # Get all links on the page
        links = await page.locator("a").evaluate_all(
            """elements => elements.map(a => ({
                text: a.innerText.trim(),
                href: a.href
            }))"""
        )

        startups = []
        seen_urls = set()

        for link in links:

            url = link["href"]
            name = link["text"].strip()

            # YC company pages look like:
            # https://www.ycombinator.com/companies/company-name

            if "/companies/" not in url:
                continue

            if "/industry/" in url:
                continue

            if "/location/" in url:
                continue

            if "/batch/" in url:
                continue

            if "/founder/" in url:
                continue

            if url in seen_urls:
                continue

            if not name:
                continue

            seen_urls.add(url)

            startups.append({
                "schemaVersion": "1.0",
                "recordType": "STARTUP",
                "source_name": "Y Combinator",
                "source_url": url,
                "entity_name": name,
                "employee_count": "",
                "collected_at": datetime.now(
                    timezone.utc
                ).isoformat()
            })

            if len(startups) >= 1000:
                break

        await browser.close()

        return startups


def save_startups(startups):

    filename = "data/output/startups.csv"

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
            "entity_name",
            "employee_count",
            "collected_at"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(startups)

    print()
    print("================================")
    print("STARTUP COLLECTION FINISHED")
    print("================================")
    print("Total startups:", len(startups))
    print("Saved to:", filename)


async def main():

    startups = await collect_startups()

    save_startups(startups)


if __name__ == "__main__":
    asyncio.run(main())