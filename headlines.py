import re
import sys

import requests
from bs4 import BeautifulSoup

URL = "https://www.cricbuzz.com/cricket-news"
BASE_URL = "https://www.cricbuzz.com"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}
# Story links look like /cricket-news/141366/some-slug
SELECTOR = 'a[href^="/cricket-news/"]'
STORY_HREF = re.compile(r"^/cricket-news/\d+/")
MAX_HEADLINES = 5


def fetch_page(url: str) -> str:
    """Download the page and return its HTML, or exit if the request fails."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
    except requests.RequestException as error:
        sys.exit(f"Request failed: {error}")

    if response.status_code != 200:
        sys.exit(f"Could not load the page. Status code: {response.status_code}")
    return response.text


def extract_headlines(html: str) -> list[str]:
    """Return up to 5 unique, non-empty headlines from the HTML."""
    soup = BeautifulSoup(html, "html.parser")
    headlines: list[str] = []
    seen: set[str] = set()

    for link in soup.select(SELECTOR):
        # Keep only links to individual stories, not section pages
        if not STORY_HREF.match(link.get("href", "")):
            continue
        text = link.get_text(strip=True)
        if not text or text in seen:
            continue
        seen.add(text)
        headlines.append(text)
        if len(headlines) == MAX_HEADLINES:
            break
    return headlines


def main() -> None:
    html = fetch_page(URL)
    headlines = extract_headlines(html)

    if not headlines:
        sys.exit("No headlines found. Check the selector or whether the page uses JavaScript.")

    for number, headline in enumerate(headlines, 1):
        print(f"{number}. {headline}")

    if len(headlines) < MAX_HEADLINES:
        print(f"\nOnly {len(headlines)} headline(s) found.")


if __name__ == "__main__":
    main()