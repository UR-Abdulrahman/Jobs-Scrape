"""
Tool: scrape_job_listings.py
Purpose: Scrape job listing cards from dailyremote.com search results using Firecrawl.

Usage:
    python tools/scrape_job_listings.py <search_term> [--max-pages N]

Output:
    JSON array of job objects written to .tmp/jobs_<search_term_snake>.json
    Progress printed to stderr
    Exits with code 0 on success, 1 on failure
"""

import sys
import json
import time
import re
import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from firecrawl import FirecrawlApp
from bs4 import BeautifulSoup

load_dotenv()

BASE_URL = "https://dailyremote.com"


def fetch_page_html(app: FirecrawlApp, search_term: str, page_num: int) -> str | None:
    url = f"{BASE_URL}/?search={search_term.replace(' ', '+')}&page={page_num}"
    try:
        result = app.scrape(url, formats=["html"])
        html = getattr(result, "html", None)
        if not html:
            # Try dict-style access in case SDK returns a dict
            if isinstance(result, dict):
                html = result.get("html")
        return html
    except Exception as e:
        print(f"  [error] Firecrawl failed on page {page_num}: {e}", file=sys.stderr)
        return None


def extract_emoji_field(text: str, emoji: str, next_emojis: list[str]) -> str:
    """Extract the text that follows an emoji marker, stopping at the next emoji."""
    if emoji not in text:
        return ""
    after = text.split(emoji, 1)[1]
    for stop in next_emojis:
        if stop in after:
            after = after.split(stop, 1)[0]
    return after.strip()


def parse_jobs(html: str, page_num: int, search_term: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    jobs = []

    # Job cards are <a> tags linking to /remote-job/...
    cards = soup.find_all("a", href=re.compile(r"^/remote-job/"))

    # Deduplicate by href (same card can appear multiple times in DOM)
    seen_hrefs = set()
    for card in cards:
        href = card.get("href", "")
        if href in seen_hrefs:
            continue
        seen_hrefs.add(href)

        full_text = card.get_text(separator=" ", strip=True)

        # --- Title: usually in an <h2> or the first heading-like element ---
        title_el = (
            card.find(["h2", "h3", "h4"])
            or card.find(class_=re.compile(r"title|job-title|position", re.I))
        )
        title = title_el.get_text(strip=True) if title_el else ""

        # Fallback: first substantial text chunk before any emoji
        if not title:
            for emoji in ["🌎", "💵", "⭐", "💼"]:
                if emoji in full_text:
                    title = full_text.split(emoji)[0].strip()
                    break
            if not title:
                title = full_text[:80]

        # --- Company: look for a dedicated company element ---
        company_el = card.find(class_=re.compile(r"company|employer|org", re.I))
        company = company_el.get_text(strip=True) if company_el else ""

        # --- Emoji-delimited fields ---
        location = extract_emoji_field(full_text, "🌎", ["💵", "⭐", "💼"])
        salary = extract_emoji_field(full_text, "💵", ["🌎", "⭐", "💼"])
        experience = extract_emoji_field(full_text, "⭐", ["🌎", "💵", "💼"])

        # --- Job Type: look for common labels in the card text ---
        job_type = ""
        for jt in ["Full Time", "Part Time", "Contract", "Freelance", "Internship", "Temporary"]:
            if jt.lower() in full_text.lower():
                job_type = jt
                break

        # --- Category: links matching /remote-*-jobs ---
        category_links = card.find_all("a", href=re.compile(r"^/remote-.+-jobs"))
        categories = [a.get_text(strip=True) for a in category_links if a.get_text(strip=True)]
        category = categories[0] if categories else ""

        # --- Skills/Tags: smaller tag-like links (shorter text, not the category) ---
        tag_links = card.find_all("a", href=re.compile(r"remote-.+"))
        tags = []
        for a in tag_links:
            t = a.get_text(strip=True)
            if t and t != category and len(t) < 40:
                tags.append(t)
        # Remove duplicates while preserving order
        seen_tags: set[str] = set()
        unique_tags = []
        for t in tags:
            if t not in seen_tags:
                seen_tags.add(t)
                unique_tags.append(t)
        skills = ", ".join(unique_tags)

        # --- Date Posted: look for time element or relative-date patterns ---
        date_posted = ""
        time_el = card.find("time")
        if time_el:
            date_posted = time_el.get("datetime", "") or time_el.get_text(strip=True)
        if not date_posted:
            date_pattern = re.search(
                r"\b(\d+\s+(?:hour|day|week|month)s?\s+ago|yesterday|today|just now)\b",
                full_text,
                re.I,
            )
            if date_pattern:
                date_posted = date_pattern.group(0)

        jobs.append({
            "Title": title,
            "Company": company,
            "Job Type": job_type,
            "Location": location,
            "Salary": salary,
            "Experience Level": experience,
            "Category": category,
            "Skills/Tags": skills,
            "Date Posted": date_posted,
            "Job URL": BASE_URL + href,
            "Search Term": search_term,
            "Page Number": page_num,
        })

    return jobs


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape job listings from dailyremote.com")
    parser.add_argument("search_term", help="Search keyword (e.g. 'social media')")
    parser.add_argument(
        "--max-pages", type=int, default=None, help="Maximum number of pages to scrape"
    )
    args = parser.parse_args()

    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        print("Error: FIRECRAWL_API_KEY not set in .env", file=sys.stderr)
        sys.exit(1)

    app = FirecrawlApp(api_key=api_key)
    search_term = args.search_term
    max_pages = args.max_pages

    # Output path
    out_dir = Path(__file__).parent.parent / ".tmp"
    out_dir.mkdir(exist_ok=True)
    slug = re.sub(r"[^\w]+", "_", search_term.lower()).strip("_")
    out_path = out_dir / f"jobs_{slug}.json"

    all_jobs: list[dict] = []
    page = 1

    while True:
        if max_pages and page > max_pages:
            break

        print(f"Fetching page {page}...", file=sys.stderr)
        html = fetch_page_html(app, search_term, page)

        if not html:
            print(f"  No HTML returned for page {page}. Stopping.", file=sys.stderr)
            break

        jobs = parse_jobs(html, page, search_term)
        print(f"  Found {len(jobs)} jobs on page {page}.", file=sys.stderr)

        if not jobs:
            print("  No jobs found. End of results.", file=sys.stderr)
            break

        all_jobs.extend(jobs)
        page += 1

        # Polite delay between requests
        if not (max_pages and page > max_pages):
            time.sleep(1.5)

    # Save JSON
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_jobs, f, ensure_ascii=False, indent=2)

    print(f"Scraped {len(all_jobs)} jobs -> {out_path}")


if __name__ == "__main__":
    main()
