# Tools

Python scripts that do the actual work. Each tool handles one specific task — an API call, a data transformation, a file operation — and does it reliably every time.

## Conventions

**Structure**
- Accept inputs via command-line arguments (`sys.argv`) or stdin
- Print results to stdout
- Print errors to stderr
- Exit with code `0` on success, `1` on failure

**Credentials**
- Load from `.env` using `python-dotenv`
- Never hardcode keys or secrets

**Scope**
- One tool, one job. If a script is doing two unrelated things, split it.

**Naming**
- `verb_noun.py` — e.g., `scrape_single_site.py`, `write_google_sheet.py`, `send_slack_message.py`

## Example

```bash
# Run a tool directly
python tools/scrape_single_site.py https://example.com

# Pipe output to a file in .tmp/
python tools/scrape_single_site.py https://example.com > .tmp/scraped.txt
```

## Available Tools

| Tool | Description |
|------|-------------|
| `scrape_single_site.py` | Fetch a URL and return clean text |
