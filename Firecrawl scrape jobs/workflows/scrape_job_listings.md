# Workflow: Scrape Job Listings to Excel

## Objective

Scrape all paginated job listing cards from [dailyremote.com](https://dailyremote.com) for a given search term and export the results to a formatted Excel file for review.

## Inputs Required

| Input | Description | Example |
|-------|-------------|---------|
| `search_term` | The keyword to search for | `social media` |
| `--max-pages` | (Optional) Cap on pages to scrape | `5` |

## Steps

### Step 1 — Scrape listings

**Tool:** `tools/scrape_job_listings.py`

**Command:**
```bash
python tools/scrape_job_listings.py "social media"
```

**What it does:**
- Iterates through all result pages (detected automatically — stops when a page returns 0 jobs)
- Uses Firecrawl API to fetch each page's HTML (bypasses Cloudflare protection)
- Parses job cards with BeautifulSoup, extracting all available fields
- Applies a 1.5-second polite delay between requests
- Saves output to `.tmp/jobs_social_media.json`

**Expected output:**
```
Fetching page 1...
  Found 20 jobs on page 1.
Fetching page 2...
  ...
Scraped 612 jobs → .tmp/jobs_social_media.json
```

### Step 2 — Export to Excel

**Tool:** `tools/export_to_excel.py`

**Command:**
```bash
python tools/export_to_excel.py .tmp/jobs_social_media.json
```

**What it does:**
- Reads the JSON file produced in Step 1
- Creates a pandas DataFrame with a fixed column order
- Writes a formatted `.xlsx` file with: frozen/bold header row, auto-sized columns, alternating row shading, clickable hyperlinks on the Job URL column, and auto-filter enabled

**Expected output:**
```
Exported 612 rows → .tmp/jobs_social_media.xlsx
```

## Expected Output Fields

| Column | Notes |
|--------|-------|
| Title | Job title |
| Company | Employer name (may be blank if not in card HTML) |
| Job Type | Full Time / Part Time / Contract / Freelance / Internship |
| Location | Country/region (after 🌎 emoji) |
| Salary | Pay range — often blank, only when listed |
| Experience Level | Years of experience (after ⭐ emoji) |
| Category | Job category (e.g. Marketing, Writing) |
| Skills/Tags | Comma-separated skill tags |
| Date Posted | Relative date ("2 days ago", "Yesterday") |
| Job URL | Clickable link to the full job posting |
| Search Term | The search keyword used (for traceability) |
| Page Number | Which result page the job appeared on |

## Edge Cases & Known Issues

- **Cloudflare:** The site uses Cloudflare protection. Plain `requests` will fail. Always use Firecrawl.
- **Firecrawl credits:** Each page costs 1 Firecrawl credit. ~21 pages = 21 credits (well within free tier).
- **Salary often blank:** Most listings don't show salary on the card — this is expected.
- **Company name:** The company element varies by listing. If blank, check the Job URL for details.
- **Pagination end detection:** The scraper stops when a page returns 0 parsed job cards. If the last page only has a few listings, they are still captured.
- **Rate limiting:** The 1.5-second delay is conservative. If you see Firecrawl errors, increase it.
- **Search term variations:** Use `--max-pages 1` to do a quick test before a full run.

## Notes

- All output files go to `.tmp/` — these are regenerable intermediates, not final deliverables.
- The JSON intermediate (`.tmp/jobs_*.json`) is useful for re-running the export with different formatting without re-scraping.
- To scrape a different search term: `python tools/scrape_job_listings.py "content writer"` — output will be `.tmp/jobs_content_writer.json`.
