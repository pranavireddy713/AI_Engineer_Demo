import asyncio
import csv
from playwright.async_api import async_playwright


INPUT_FILE = "data/output/products.csv"
OUTPUT_FILE = "data/output/products_final.csv"


def normalize_pricing(text):

    text = text.lower()

    if "enterprise" in text:
        return "ENTERPRISE"

    if "freemium" in text:
        return "FREEMIUM"

    if "free" in text:
        return "FREE"

    if "$" in text or "paid" in text or "pricing" in text:
        return "PAID"

    return ""


async def get_product_details(browser, product):

    page = await browser.new_page()

    try:

        await page.goto(
            product["source_url"],
            wait_until="domcontentloaded",
            timeout=60000
        )

        await page.wait_for_timeout(1000)

        text = await page.locator("body").inner_text()

        product["pricing_model"] = normalize_pricing(text)

        print(
            "✓",
            product["product_name"],
            "|",
            product["pricing_model"] or "Not found"
        )

        return product

    except Exception as e:

        print(
            "✗",
            product["product_name"],
            "| Error:",
            str(e)
        )

        return product

    finally:

        await page.close()


async def main():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        products = list(reader)

    print("Total products:", len(products))

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True
        )

        # Process 10 at a time
        semaphore = asyncio.Semaphore(10)

        async def process(product):

            async with semaphore:

                return await get_product_details(
                    browser,
                    product
                )

        tasks = [
            process(product)
            for product in products
        ]

        results = await asyncio.gather(*tasks)

        await browser.close()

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
    print("PRODUCT ENRICHMENT COMPLETE")
    print("==============================")
    print("Total products:", len(results))
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    asyncio.run(main())