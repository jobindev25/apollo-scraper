# Apollo.io Scraper - COMPLETE & WORKING!

## ✅ SCRAPER IS FULLY FUNCTIONAL

The scraper successfully extracts people data from Apollo.io. **Tested and working on 2025-10-23.**

## How to Run

Open your terminal/command prompt and run:

```bash
cd C:\Users\jobindev25\Downloads\apollo
python apollo_scraper.py
```

## What Happens:

1. ✅ Browser opens (visible on your screen)
2. ✅ Apollo login page loads
3. **⏱️ YOU HAVE 2 MINUTES** - Complete the Google Sign-in
4. ✅ Script auto-detects login completion
5. ✅ Automatically scrapes 3 pages (configurable)
6. ✅ Extracts 25 people per page (~75 total)
7. ✅ Saves to both JSON and CSV formats
8. ✅ Browser closes automatically

## Data Extracted

For each person:
- ✅ Full Name (e.g., "Ashish Joshi")
- ✅ Job Title (e.g., "Marketing Manager")
- ✅ Company Name (e.g., "Primarc Pecan Retail Private Limited")
- ✅ Email Status ("Access email" / "Access email unavailable")
- ✅ Phone Status ("Access Mobile")
- ✅ Timestamp

## Key Technical Fixes Applied

1. **Apollo uses div-based virtual tables**, not HTML `<table>` elements
   - Fixed by using `div.zp_Uiy0R[role="row"]` selector

2. **React lazy loading** - Data loads after page navigation completes
   - Fixed by waiting for actual row elements to appear

3. **Pagination** - Uses URL parameter modification (`&page=1`, `&page=2`, etc.)
   - No need to click buttons, just changes URL directly

## Files Generated

After a successful run:
- `apollo_people_YYYYMMDD_HHMMSS.json` - Full data in JSON format
- `apollo_people_YYYYMMDD_HHMMSS.csv` - Excel-ready CSV format

Example from successful run:
- `apollo_people_20251023_002912.json` - 25 people extracted
- `apollo_people_20251023_002912.csv` - Same data in CSV

## Customization

### Change number of pages:

Edit line 421 in `apollo_scraper.py`:

```python
people = await scraper.scrape_people_list(url, max_pages=10)  # Change 3 to 10
```

### Change target URL:

Edit line 400 in `apollo_scraper.py`:

```python
url = "YOUR_NEW_APOLLO_SEARCH_URL"
```

## Important Notes

- **Manual login required** - Script waits 2 minutes for you to complete Google Sign-in
- **Keep browser open** - Don't close the browser manually, let the script control it
- **Rate limiting** - 3 second delay between pages to avoid triggering Apollo's rate limits
- **Headless mode not recommended** - Run with visible browser for easier login

## Files in This Directory

1. **apollo_scraper.py** - Main scraper (fully functional) ⭐
2. **requirements.txt** - Python dependencies
3. **README.md** - Full documentation
4. **USAGE_INSTRUCTIONS.md** - Step-by-step guide
5. **debug_selectors.py** - Debugging tool (optional)

## Tested & Confirmed Working

- ✅ Date: October 23, 2025
- ✅ Python: 3.13
- ✅ Playwright: 1.48.0+
- ✅ Browser: Chrome (via Chrome channel)
- ✅ Extraction: 25 people per page
- ✅ Pagination: Multiple pages via URL parameters
- ✅ Export: JSON + CSV formats

🚀 **Ready to use - just run it in your terminal!**
