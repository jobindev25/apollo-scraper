# Apollo.io People Scraper

A Python-based browser automation tool to scrape people data from Apollo.io using Playwright.

## Features

- Browser automation with Playwright
- Handles authentication (manual login)
- Scrapes people listings with all available details
- Pagination support
- Exports data to JSON and CSV formats
- Debug screenshots for troubleshooting
- Handles dynamic content loading

## Prerequisites

- Python 3.7 or higher
- Valid Apollo.io account

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

## Usage

### Basic Usage

1. Open the script and modify the URL in the `main()` function if needed (line ~260):
```python
url = "https://app.apollo.io/#/people?..."
```

2. Run the scraper:
```bash
python apollo_scraper.py
```

3. When the browser opens:
   - A login page will appear
   - Log in manually with your Apollo.io credentials
   - After successful login, return to the terminal and press Enter
   - The script will automatically start scraping

4. The script will:
   - Navigate through pages (default: 3 pages, configurable)
   - Extract people data
   - Save results to JSON and CSV files with timestamps

### Configuration Options

In the `main()` function, you can configure:

```python
# Run in headless mode (no visible browser)
scraper = ApolloScraper(headless=True)

# Number of pages to scrape
people = await scraper.scrape_people_list(url, max_pages=5)

# Output format
await scraper.save_results(people, output_format='json')  # or 'csv'
```

## Output

The scraper generates files with timestamps:
- `apollo_people_YYYYMMDD_HHMMSS.json` - JSON format with all data
- `apollo_people_YYYYMMDD_HHMMSS.csv` - CSV format for Excel/spreadsheets
- `debug_page_X.png` - Debug screenshots if issues occur
- `current_page.png` - Screenshot of the current page being scraped

## Data Fields Extracted

The script attempts to extract:
- Name
- Job Title
- Company Name
- Location
- Full text content
- Timestamp

## Troubleshooting

### Script can't find people on the page

Apollo.io may have updated their HTML structure. The script includes:
- Multiple selector strategies
- JavaScript-based extraction fallback
- Debug screenshots saved automatically

Check `current_page.png` and `debug_page_X.png` to see what the browser sees.

### Rate limiting or blocking

If Apollo.io blocks requests:
- Increase delays between pages (modify `await asyncio.sleep()` values)
- Use `headless=False` to appear more human-like
- Reduce the number of pages scraped per session
- Take breaks between scraping sessions

### Login issues

The script uses manual login for security. Make sure to:
- Wait for the login page to fully load
- Complete any 2FA if required
- Only press Enter in the terminal after successful login

## Advanced Customization

### Modify Selectors

If Apollo.io changes their HTML structure, update selectors in `apollo_scraper.py`:

```python
# Line ~120 - Add new selectors to the list
possible_selectors = [
    'div[data-cy="people-card"]',
    '.your-new-selector-here',
    # ... add more
]
```

### Add More Data Fields

In the `extract_person_info()` method (line ~155), add more fields:

```python
email_element = await element.query_selector('.email-selector')
person['email'] = await email_element.inner_text() if email_element else ''
```

## Legal and Ethical Considerations

- Review Apollo.io's Terms of Service before scraping
- Respect rate limits and don't overload their servers
- Only scrape data you have legitimate access to
- Consider using Apollo.io's official API if available
- Be aware of data privacy regulations (GDPR, CCPA, etc.)

## Limitations

- Requires manual login (for security)
- May break if Apollo.io updates their HTML structure
- Subject to rate limiting
- Some data may require premium Apollo.io subscription

## Support

If you encounter issues:
1. Check the debug screenshots
2. Verify you're logged in successfully
3. Update the HTML selectors if Apollo.io changed their layout
4. Check console output for error messages

## License

This tool is for educational purposes. Use responsibly and in accordance with Apollo.io's Terms of Service.
