import asyncio
import csv
import re
from datetime import datetime, timezone
from playwright.async_api import async_playwright


INPUT_FILE = "data/output/startups.csv"
OUTPUT_FILE = "data/output/startups_final.csv"

CONCURRENCY = 10


async def get_startup_details(browser, startup):

    page = await browser.new_page()

    try:

        await page.goto(
            startup["source_url"],
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(1000)

        text = await page.locator("body").inner_text()

        employee_count = ""

        # Look for text such as:
        # 500 employees
        # 25 employees
        # 2 employees

        match = re.search(
            r"(\d[\d,]*)\s+employees?",
            text,
            re.IGNORECASE
        )

        if match:
            employee_count = match.group(1).replace(",", "")

        startup["employee_count"] = employee_count

        startup["collected_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        print(
            "✓",
            startup["entity_name"],
            "| employees:",
            employee_count or "Not available"
        )

        return startup

    except Exception as e:

        print(
            "✗",
            startup["entity_name"],
            "| Error:",
            str(e)
        )

        return startup

    finally:

        await page.close()


async def worker(browser, startup, semaphore):

    async with semaphore:

        return await get_startup_details(
            browser,
            startup
        )


async def main():

    # Read existing startup data

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        startups = list(reader)

    print(
        "Total startups:",
        len(startups)
    )

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True
        )

        semaphore = asyncio.Semaphore(
            CONCURRENCY
        )

        tasks = [
            worker(
                browser,
                startup,
                semaphore
            )
            for startup in startups
        ]

        results = await asyncio.gather(
            *tasks
        )

        await browser.close()

    # Save final data

    fieldnames = [
        "schemaVersion",
        "recordType",
        "source_name",
        "source_url",
        "entity_name",
        "employee_count",
        "collected_at"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

    print()
    print("==============================")
    print("STARTUP ENRICHMENT COMPLETE")
    print("==============================")
    print(
        "Total:",
        len(results)
    )
    print(
        "Saved:",
        OUTPUT_FILE
    )


if __name__ == "__main__":

    asyncio.run(main())