"""
Tool: scrape_single_site.py
Purpose: Fetch a webpage and return its clean text content.

Usage:
    python tools/scrape_single_site.py <url>

Output:
    Prints the page title and clean body text to stdout.
    Exits with code 1 on failure.
"""

import sys
import requests
from bs4 import BeautifulSoup


def scrape(url: str) -> dict:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; WAT-scraper/1.0)"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove noise
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title else "No title"
    body = soup.get_text(separator="\n", strip=True)

    # Collapse excessive blank lines
    lines = [line for line in body.splitlines() if line.strip()]
    clean_text = "\n".join(lines)

    return {"url": url, "title": title, "text": clean_text}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tools/scrape_single_site.py <url>", file=sys.stderr)
        sys.exit(1)

    target_url = sys.argv[1]

    try:
        result = scrape(target_url)
        print(f"Title: {result['title']}")
        print(f"URL:   {result['url']}")
        print("-" * 60)
        print(result["text"])
    except requests.exceptions.RequestException as e:
        print(f"Error fetching {target_url}: {e}", file=sys.stderr)
        sys.exit(1)
