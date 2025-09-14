# Authenticated Forum Web Scraper (Python)

This tool logs into a forum with a multi-step flow, crawls paginated index pages, discovers thread pages, and saves the raw inner HTML of the posts container from each thread.

## Requirements
- Python 3.11+
- Google Chrome not required (uses bundled Chromium via Playwright)

## Setup
1. Create and activate a virtualenv.
2. Install dependencies:
   - `pip install -r requirements.txt`
   - `python -m playwright install` (to install browser binaries)
3. Copy `.env.example` to `.env` and fill in values.

## Configuration
Environment variables (see `.env.example`):
- `LOGIN_PAGE_URL`, `BASE_URL`, `TARGET_URL`
- `USERNAME`, `PASSWORD`, `EMAIL_CODE`
- `SAVE_DIR` output directory
- Optional CSS selector overrides for the login flow
- Logging controls: `LOG_JSON`, `LOG_LEVEL`
 - Browser controls: `HEADLESS`, `TIMEOUT_MS`
 - Stealth controls: `STEALTH_ENABLED`, `USER_AGENT`

## Usage
- Run the scraper: `python -m src.app.cli scrape`
- Or use the helper script: `scripts/run_scrape.sh`

Outputs are saved as `.html` files in `SAVE_DIR`.

### Headless mode
- By default, the browser runs headless. To see the browser window:
  - CLI override: `python -m src.app.cli scrape --no-headless`
  - Or set in `.env`: `HEADLESS=false`

### Timeouts
- Default timeout for actions and navigation is configurable:
  - `.env`: `TIMEOUT_MS=45000`
  - CLI override per run:
    - `python -m src.app.cli scrape --timeout-ms 60000`
    - `python -m src.app.cli test-stealth --timeout-ms 60000`

### Stealth mode
- Stealth is enabled by default. Configure via:
  - `.env`: `STEALTH_ENABLED=true|false`
  - Optional fixed user agent: set `USER_AGENT` (leave empty to randomize per run)
- Test stealth against a detection page and save a screenshot:
  - `python -m src.app.cli test-stealth --output stealth.png`

## Development
- Lint: `python -m ruff check .`
- Format: `python -m black .`
- Type check: `python -m mypy src/`
- Tests: `python -m pytest`

## Notes
- The scraper relies on Playwright defaults for timeouts.
- Selectors are configurable to adapt to site changes.
