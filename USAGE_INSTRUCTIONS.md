# Apollo Scraper - Quick Start Guide

## ⚠️ IMPORTANT INSTRUCTIONS

### Before Running:
1. Make sure you have your Apollo.io login credentials ready
2. **DO NOT close the browser window manually** - let the script control it
3. The script will take 2-5 minutes to complete

### How to Run:

```bash
python apollo_scraper.py
```

### What Will Happen:

1. **Browser Opens** (Step 1)
   - A Chromium browser window will open automatically
   - You'll see the Apollo.io login page

2. **Login** (Step 2 - You have 2 minutes)
   - Complete the Google Sign-in process
   - Enter your email and password
   - Complete any 2FA if required
   - **Wait on the Apollo page** - don't navigate away

3. **Auto-Detection** (Step 3)
   - The script will automatically detect when you're logged in
   - You'll see a message: "✓ Login detected! Continuing with scraping..."

4. **Scraping** (Step 4)
   - The script will navigate to your search URL
   - It will scrape up to 3 pages of results
   - **DO NOT CLOSE THE BROWSER** during this process

5. **Results** (Step 5)
   - Data will be saved to timestamped JSON and CSV files
   - The browser will close automatically after 5 seconds

## Common Issues & Solutions

### Issue: "Target page, context or browser has been closed"
**Cause**: You closed the browser window manually
**Solution**: Run again and keep the browser open until the script finishes

### Issue: "Timeout" errors
**Cause**: Slow network or Apollo.io is overloaded
**Solution**: Run the script again - timeouts have been increased to 60 seconds

### Issue: "Could not find people list"
**Cause**: Not logged in properly, or Apollo's HTML changed
**Solution**:
- Make sure you complete the login fully
- Check the debug screenshot: `debug_page_1.png`
- You may need to update the HTML selectors in the script

### Issue: No data scraped (0 people)
**Cause**:
- Login didn't complete in time
- Apollo requires subscription for this data
- Search URL has no results

**Solution**:
- Check if you can see results when logging in manually
- Verify your Apollo subscription includes this data

## Output Files

After successful scraping, you'll find:

- `apollo_people_YYYYMMDD_HHMMSS.json` - Full data in JSON format
- `apollo_people_YYYYMMDD_HHMMSS.csv` - Data in CSV format (open in Excel)
- `debug_page_X.png` - Screenshots if errors occur
- `current_page.png` - Screenshot of the page being scraped

## Customization

### Change number of pages to scrape:
Edit line 308 in `apollo_scraper.py`:
```python
people = await scraper.scrape_people_list(url, max_pages=5)  # Change 3 to 5
```

### Change the search URL:
Edit line 288 in `apollo_scraper.py`:
```python
url = "YOUR_NEW_APOLLO_SEARCH_URL"
```

### Run in headless mode (no visible browser):
Edit line 291 in `apollo_scraper.py`:
```python
scraper = ApolloScraper(headless=True)  # Change False to True
```

## Tips for Success

1. **Stable Internet**: Ensure you have a stable internet connection
2. **Don't Touch**: Once you log in, don't interact with the browser
3. **Watch Terminal**: Monitor the terminal output for progress messages
4. **Be Patient**: Each page takes 8-10 seconds to scrape
5. **Start Small**: Test with 1-2 pages first, then increase

## Legal Reminder

- Only scrape data you have legitimate access to
- Respect Apollo.io's Terms of Service
- Don't overload their servers with too many requests
- Consider using Apollo's official API if available

## Need Help?

Check the terminal output for error messages and refer to the solutions above.
