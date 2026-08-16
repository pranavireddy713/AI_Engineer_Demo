import asyncio
import aiohttp
from bs4 import BeautifulSoup


async def fetch_page(session, url):
    try:
        async with session.get(
            url,
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"User-Agent": "Mozilla/5.0"}
        ) as response:

            html = await response.text()

            soup = BeautifulSoup(html, "html.parser")

            title = soup.title.get_text(strip=True) if soup.title else "No title"

            return {
                "url": url,
                "status": response.status,
                "title": title
            }

    except Exception as e:
        return {
            "url": url,
            "status": "ERROR",
            "title": str(e)
        }


async def main():

    urls = [
        "https://arxiv.org/",
        "https://www.python.org/",
        "https://www.wikipedia.org/"
    ]

    async with aiohttp.ClientSession() as session:

        tasks = [
            fetch_page(session, url)
            for url in urls
        ]

        results = await asyncio.gather(*tasks)

        for result in results:
            print(result)


if __name__ == "__main__":
    asyncio.run(main())