import asyncio
import csv
from datetime import datetime, timezone
from playwright.async_api import async_playwright


URL = "https://www.futurepedia.io/ai-tools"


async def collect_products():

    async with async_playwright() as p:

        browser = await p.chromium.launch(headless=True)

        page = await browser.new_page()

        print("Opening Futurepedia...")

        await page.goto(
            URL,
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(3000)

        # Scroll to load more tools
        for i in range(50):

            await page.evaluate(
                "window.scrollTo(0, document.body.scrollHeight)"
            )

            await page.wait_for_timeout(1200)

            print(f"Loading products... {i + 1}/50")

        links = await page.locator("a").evaluate_all(
            """elements => elements.map(a => ({
                text: a.innerText.trim(),
                href: a.href
            }))"""
        )

        products = []
        seen_urls = set()

        for link in links:

            name = link["text"].strip()
            url = link["href"]

            if not name:
                continue

            if url in seen_urls:
                continue

            # Keep Futurepedia tool pages
            if "futurepedia.io" not in url:
                continue

            # Ignore category/navigation pages
            if "/ai-tools/" not in url:
                continue

            seen_urls.add(url)

            products.append({
                "schemaVersion": "1.0",
                "recordType": "PRODUCT",
                "source_name": "Futurepedia",
                "source_url": url,
                "product_name": name,
                "startup_name": "",
                "pricing_model": "",
                "collected_at": datetime.now(
                    timezone.utc
                ).isoformat()
            })

            if len(products) >= 1000:
                break

        await browser.close()

        return products


def save_products(products):

    filename = "data/output/products.csv"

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
            "product_name",
            "startup_name",
            "pricing_model",
            "collected_at"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(products)

    print()
    print("==============================")
    print("PRODUCT COLLECTION COMPLETE")
    print("==============================")
    print("Total products:", len(products))
    print("Saved:", filename)


async def main():

    products = await collect_products()

    save_products(products)


if __name__ == "__main__":

    asyncio.run(main())