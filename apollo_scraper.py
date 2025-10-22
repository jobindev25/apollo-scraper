"""
Apollo.io People Scraper
This script uses Playwright to scrape people data from Apollo.io
"""

import asyncio
import json
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
from playwright_stealth import Stealth
from datetime import datetime
import csv
import random


class ApolloScraper:
    def __init__(self, headless=False, session_dir='./browser_session'):
        self.headless = headless
        self.session_dir = session_dir
        self.browser = None
        self.context = None
        self.page = None

    async def human_delay(self, min_ms=500, max_ms=2000):
        """Add random human-like delay"""
        delay = random.uniform(min_ms / 1000, max_ms / 1000)
        await asyncio.sleep(delay)

    async def move_mouse_randomly(self):
        """Simulate random mouse movement"""
        try:
            x = random.randint(100, 1800)
            y = random.randint(100, 900)
            await self.page.mouse.move(x, y)
            await self.human_delay(100, 500)
        except:
            pass

    async def initialize(self):
        """Initialize the browser and context with persistent session + stealth mode"""
        import os

        playwright = await async_playwright().start()

        # Create session directory if it doesn't exist
        os.makedirs(self.session_dir, exist_ok=True)

        # Launch browser with extensive stealth settings
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-site-isolation-trials',
                '--disable-features=BlockInsecurePrivateNetworkRequests',
                # Additional stealth args
                '--disable-infobars',
                '--window-size=1920,1080',
                '--start-maximized',
                '--disable-extensions',
                '--no-first-run',
                '--no-default-browser-check',
                '--disable-logging',
                '--disable-permissions-api',
                '--ignore-certificate-errors',
            ],
            channel='chrome'  # Use actual Chrome instead of Chromium
        )

        # Create context with realistic browser fingerprint
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            storage_state=os.path.join(self.session_dir, 'session.json') if os.path.exists(os.path.join(self.session_dir, 'session.json')) else None,
            # Additional fingerprinting
            extra_http_headers={
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Upgrade-Insecure-Requests': '1',
            },
            # Permissions
            permissions=['geolocation', 'notifications'],
            geolocation={'latitude': 40.7128, 'longitude': -74.0060},  # New York
            color_scheme='light',
        )

        # Advanced stealth scripts
        await self.context.add_init_script("""
            // Remove webdriver flag
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });

            // Override plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });

            // Override languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });

            // Override permissions
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );

            // Mock chrome object
            window.chrome = {
                runtime: {},
                loadTimes: function() {},
                csi: function() {},
                app: {}
            };

            // Hide automation
            delete navigator.__proto__.webdriver;

            // Override toString to hide proxy
            const originalToString = Function.prototype.toString;
            Function.prototype.toString = function() {
                if (this === window.navigator.permissions.query) {
                    return 'function query() { [native code] }';
                }
                return originalToString.call(this);
            };
        """)

        self.page = await self.context.new_page()

        # Apply playwright-stealth
        stealth = Stealth()
        await stealth.apply_stealth_async(self.page)

        # Check if we have a saved session
        session_file = os.path.join(self.session_dir, 'session.json')
        if os.path.exists(session_file):
            print(">>> Found saved session - will try to use it")

    async def login(self, email, password):
        """
        Login to Apollo.io - supports session persistence
        Note: You'll need to handle the login flow based on Apollo's current UI
        """
        import os

        # Check if we already have a valid session
        session_file = os.path.join(self.session_dir, 'session.json')
        if os.path.exists(session_file):
            print("\n>>> Trying to use saved session...")
            # Try to navigate directly to Apollo
            try:
                await self.page.goto('https://app.apollo.io/#/people', timeout=30000)
                await asyncio.sleep(3)

                # Check if we're logged in
                current_url = self.page.url
                if 'login' not in current_url.lower() and 'signin' not in current_url.lower() and 'people' in current_url:
                    print(">>> Session is valid! Already logged in. Skipping manual login.")
                    return
                else:
                    print(">>> Saved session expired. Need to log in again...")
            except Exception as e:
                print(f">>> Could not use saved session: {e}")

        # Need to perform manual login
        print("\nNavigating to Apollo.io login page...")
        await self.page.goto('https://app.apollo.io/#/login')

        # Wait for page to load
        await asyncio.sleep(3)

        print("\n" + "="*60)
        print("PLEASE LOG IN TO APOLLO.IO IN THE BROWSER WINDOW")
        print("="*60)
        print("\nYou have 2 minutes to complete the login...")
        print("The script will auto-detect when you're logged in.\n")

        # Wait for successful login by detecting URL change or dashboard element
        login_timeout = 120000  # 2 minutes in milliseconds
        login_successful = False

        try:
            # Wait for either the people page or dashboard to load (indicates successful login)
            print("Waiting for login completion...")
            await self.page.wait_for_url('**/people**', timeout=login_timeout)
            print(">>> Login detected! Continuing with scraping...")
            login_successful = True
        except Exception as e:
            # Fallback: wait a bit longer and check if we're on any authenticated page
            print("Login timeout reached. Checking current page...")
            current_url = self.page.url
            if 'login' not in current_url.lower() and 'signin' not in current_url.lower():
                print("Appears to be logged in. Continuing...")
                login_successful = True
            else:
                print("WARNING: Still on login page. The scraper may not work correctly.")
                print(f"Current URL: {current_url}")
                await asyncio.sleep(10)

        # Save session if login was successful
        if login_successful:
            try:
                print("\n>>> Saving session for future use...")
                await self.context.storage_state(path=session_file)
                print(f">>> Session saved to: {session_file}")
                print(">>> Next time you run the script, you won't need to log in again!")
            except Exception as e:
                print(f"WARNING: Could not save session: {e}")

    async def wait_for_captcha_solving(self):
        """
        Detect Cloudflare CAPTCHA and wait for user to solve it manually
        """
        try:
            # Check for Cloudflare CAPTCHA challenge
            captcha_selectors = [
                'div:has-text("Verify you are human")',
                'input[type="checkbox"][id*="challenge"]',
                'iframe[src*="challenges.cloudflare.com"]',
                '#challenge-stage',
                '.cf-challenge'
            ]

            for selector in captcha_selectors:
                try:
                    captcha_element = await self.page.query_selector(selector)
                    if captcha_element:
                        print("\n" + "="*60)
                        print("🤖 CLOUDFLARE CAPTCHA DETECTED!")
                        print("="*60)
                        print("Please solve the CAPTCHA manually in the browser window:")
                        print("1. Check the 'Verify you are human' box")
                        print("2. Complete any additional challenges if they appear")
                        print("3. Wait for the page to load")
                        print("\nThe script will automatically continue once solved...")
                        print("="*60 + "\n")

                        # Wait for CAPTCHA to disappear (max 5 minutes)
                        max_wait = 300  # 5 minutes
                        check_interval = 2  # Check every 2 seconds
                        elapsed = 0

                        while elapsed < max_wait:
                            await asyncio.sleep(check_interval)
                            elapsed += check_interval

                            # Check if CAPTCHA is gone
                            captcha_still_present = await self.page.query_selector(selector)
                            if not captcha_still_present:
                                print("✓ CAPTCHA solved! Continuing...\n")
                                await asyncio.sleep(3)  # Give page time to fully load
                                return True

                            if elapsed % 30 == 0:  # Print progress every 30 seconds
                                remaining = max_wait - elapsed
                                print(f"⏳ Waiting for CAPTCHA... ({remaining}s remaining)")

                        print("⚠️  CAPTCHA timeout reached. Will try to continue anyway...")
                        return False
                except:
                    continue
        except Exception as e:
            print(f"Error checking for CAPTCHA: {e}")

        return False

    async def scrape_people_list(self, url, max_pages=1):
        """
        Scrape people data from the given Apollo.io search URL
        """
        all_people = []

        for page_num in range(1, max_pages + 1):
            # Update URL with current page number
            if '&page=' in url or '?page=' in url:
                # Replace existing page parameter
                import re
                current_page_url = re.sub(r'[&?]page=\d+', f'&page={page_num}', url)
            else:
                # Add page parameter
                current_page_url = f"{url}&page={page_num}"

            print(f"\n{'='*60}")
            print(f"Scraping page {page_num}/{max_pages}")
            print(f"{'='*60}")
            print(f"Navigating to: {current_page_url}")

            # Add random delay before navigation
            await self.human_delay(1000, 3000)

            # Random mouse movement before navigation
            await self.move_mouse_randomly()

            await self.page.goto(current_page_url, wait_until='domcontentloaded', timeout=60000)

            # Wait a moment for page to settle with random delay
            await self.human_delay(2000, 4000)

            # Another random mouse movement
            await self.move_mouse_randomly()

            # Check for and wait for CAPTCHA to be solved
            await self.wait_for_captcha_solving()

            # Save debug info for first page only
            if page_num == 1:
                print("Saving page state after navigation...")
                await self.page.screenshot(path='after_navigation.png', full_page=True)
                html_content = await self.page.content()
                with open('page_after_navigation.html', 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print("Saved: after_navigation.png and page_after_navigation.html")

            # Check if we're actually logged in
            current_url = self.page.url
            if 'login' in current_url.lower() or 'signin' in current_url.lower():
                print("ERROR: Still on login page! Login was not completed.")
                return []

            # Wait for Apollo's people list to actually appear
            print("Waiting for people list to load...")
            try:
                await self.page.wait_for_selector('div.zp_Uiy0R[role="row"]',
                                                 state='visible',
                                                 timeout=60000)
                print(">>> People list rows found!")
                # Wait for all rows to render
                await asyncio.sleep(5)
            except Exception as e:
                print(f"WARNING: Could not find people list rows: {e}")
                print("Will try to extract anyway...")
                await asyncio.sleep(3)

            # Extract people data
            people_on_page = await self.extract_people_data()

            if not people_on_page:
                print(f"No people found on page {page_num}")
                await self.page.screenshot(path=f'debug_page_{page_num}.png', full_page=True)
                html_content = await self.page.content()
                with open(f'debug_page_{page_num}.html', 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"Saved debug_page_{page_num}.png and debug_page_{page_num}.html")
                break

            all_people.extend(people_on_page)
            print(f"Found {len(people_on_page)} people on page {page_num}")
            print(f"Total people collected so far: {len(all_people)}")

            # Wait a bit before loading next page to avoid rate limiting
            if page_num < max_pages:
                print(f"\nWaiting 3 seconds before loading page {page_num + 1}...")
                await asyncio.sleep(3)

        return all_people

    async def check_and_handle_rate_limit_popup(self):
        """
        Check for Apollo's rate limit error popup and handle it
        Returns True if popup was found and handled
        """
        try:
            # Look for the error dialog
            error_dialog = await self.page.query_selector('div[role="dialog"]:has-text("Error")')
            if error_dialog:
                # Check if it's the rate limit message
                dialog_text = await error_dialog.inner_text()
                if '5 minutes' in dialog_text or 'prospected from Apollo' in dialog_text:
                    print("\n" + "="*60)
                    print("⚠️  RATE LIMIT DETECTED!")
                    print("="*60)
                    print("Apollo detected recent prospecting activity.")
                    print("Waiting 5 minutes before continuing...")
                    print("="*60 + "\n")

                    # Click OK button to dismiss
                    ok_button = await error_dialog.query_selector('button:has-text("Okay")')
                    if ok_button:
                        await ok_button.click()
                        await asyncio.sleep(2)

                    # Wait 5 minutes (300 seconds) + a little buffer
                    wait_time = 310
                    for remaining in range(wait_time, 0, -30):
                        print(f"⏳ Waiting... {remaining} seconds remaining")
                        await asyncio.sleep(30)

                    print("✓ Wait complete! Resuming scraping...\n")
                    return True
        except Exception as e:
            pass
        return False

    async def extract_people_data(self):
        """
        Extract people data from the current page
        Apollo doesn't use standard tables - use JavaScript to extract visible text
        Now with actual email extraction by clicking email buttons + rate limit handling
        """
        people = []

        # Take a screenshot for debugging
        await self.page.screenshot(path='current_page.png')

        print("Extracting people data with email reveal and rate limit handling...")

        # First, get all the rows
        try:
            rows = await self.page.query_selector_all('div.zp_Uiy0R[role="row"]')
            print(f"Found {len(rows)} rows to process")
            print("Note: Adding delays between clicks to respect Apollo's rate limits\n")

            for idx, row in enumerate(rows):
                try:
                    # Check for rate limit popup before processing each row
                    await self.check_and_handle_rate_limit_popup()

                    # Extract basic info using JavaScript
                    person_data = await row.evaluate("""
                        (row) => {
                            // Extract name
                            const nameCell = row.querySelector('[data-testid="contact-name-cell"] a');
                            const name = nameCell ? nameCell.innerText.trim() : '';

                            // Extract job title
                            const titleCell = row.querySelector('[role="gridcell"][aria-colindex="2"] span.zp_FEm_X');
                            const jobTitle = titleCell ? titleCell.innerText.trim() : '';

                            // Extract company name
                            const companyLink = row.querySelector('span.zp_xvo3G');
                            const company = companyLink ? companyLink.innerText.trim() : '';

                            return { name, jobTitle, company };
                        }
                    """)

                    if not person_data['name']:
                        continue

                    # Now try to extract actual email by clicking the button
                    email = 'No email'
                    phone = 'No phone'

                    try:
                        # Close any backdrop/modal that might be blocking
                        try:
                            close_buttons = await self.page.query_selector_all('button[aria-label="Close"], div[data-backdrop]')
                            for close_btn in close_buttons:
                                try:
                                    await close_btn.click(timeout=1000)
                                    await asyncio.sleep(0.3)
                                except:
                                    pass
                        except:
                            pass

                        # Find email button in this row
                        email_button = await row.query_selector('button[data-tour-id*="email"]')
                        if email_button:
                            # Check button text to see if email is already visible or needs to be revealed
                            button_text = await email_button.inner_text()

                            if '@' in button_text:
                                # Email is already visible
                                email = button_text.strip()
                            elif 'Access email' in button_text or 'Reveal' in button_text:
                                # Need to click to reveal
                                try:
                                    # Use force click to bypass overlays
                                    await email_button.click(force=True, timeout=5000)

                                    # Wait for email to appear
                                    await asyncio.sleep(1.5)

                                    # Check for rate limit popup after click
                                    popup_appeared = await self.check_and_handle_rate_limit_popup()

                                    # Try to extract email from the button or nearby element after click
                                    email_text = await email_button.inner_text()
                                    if '@' in email_text:
                                        email = email_text.strip()
                                    else:
                                        # Sometimes email appears in a tooltip or nearby span
                                        email_span = await row.query_selector('a[href^="mailto:"]')
                                        if email_span:
                                            email = await email_span.inner_text()
                                        else:
                                            # Try to find in the cell's HTML
                                            email_cell = await row.query_selector('[role="gridcell"][aria-colindex="3"]')
                                            if email_cell:
                                                cell_html = await email_cell.inner_html()
                                                import re
                                                email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', cell_html)
                                                if email_match:
                                                    email = email_match.group(0)
                                                else:
                                                    email = 'Email revealed (check UI)'
                                            else:
                                                email = 'Email revealed (check UI)'

                                    # Add delay between email clicks to avoid rate limiting
                                    print(f"  [{idx + 1}/{len(rows)}] {person_data['name']}: {email}")
                                    await asyncio.sleep(3)  # 3 second delay between each email reveal

                                except Exception as click_error:
                                    error_msg = str(click_error)
                                    if 'Timeout' not in error_msg:
                                        print(f"  [{idx + 1}/{len(rows)}] Could not reveal email for {person_data['name']}: {error_msg[:50]}")
                                    email = 'Access email (click failed)'
                            else:
                                email = button_text.strip()
                    except Exception as e:
                        email = f'Error: {str(e)[:30]}'

                    # Extract phone (similar approach)
                    try:
                        phone_button = await row.query_selector('button[data-tour-id*="phone"]')
                        if phone_button:
                            phone_text = await phone_button.inner_text()
                            phone = phone_text.strip()
                    except Exception as e:
                        phone = 'No phone data'

                    person = {
                        'name': person_data['name'],
                        'job_title': person_data['jobTitle'],
                        'company': person_data['company'],
                        'email': email,
                        'phone': phone,
                        'scraped_at': datetime.now().isoformat()
                    }

                    people.append(person)

                except Exception as e:
                    print(f"Error processing row {idx}: {e}")
                    continue

            print(f"\n✓ Successfully extracted {len(people)} people with email data")

        except Exception as e:
            print(f"Error in extract_people_data: {e}")
            import traceback
            traceback.print_exc()

            # Fallback to old method
            print("Falling back to basic extraction without email reveal...")
            people = await self.extract_people_data_basic()

        return people

    async def extract_people_data_basic(self):
        """
        Fallback method - basic extraction without clicking email buttons
        """
        print("Using basic extraction method...")

        js_extraction = """
        () => {
            const people = [];
            const allRows = document.querySelectorAll('div.zp_Uiy0R[role="row"]');

            allRows.forEach((row) => {
                try {
                    const nameCell = row.querySelector('[data-testid="contact-name-cell"] a');
                    const name = nameCell ? nameCell.innerText.trim() : '';

                    const titleCell = row.querySelector('[role="gridcell"][aria-colindex="2"] span.zp_FEm_X');
                    const jobTitle = titleCell ? titleCell.innerText.trim() : '';

                    const companyLink = row.querySelector('span.zp_xvo3G');
                    const company = companyLink ? companyLink.innerText.trim() : '';

                    const emailButton = row.querySelector('button[data-tour-id*="email"]');
                    const emailText = emailButton ? emailButton.innerText.trim() : '';

                    const phoneButton = row.querySelector('button[data-tour-id*="phone"]');
                    const phoneText = phoneButton ? phoneButton.innerText.trim() : '';

                    if (name) {
                        people.push({
                            name: name,
                            job_title: jobTitle,
                            company: company,
                            email: emailText,
                            phone: phoneText,
                            scraped_at: new Date().toISOString()
                        });
                    }
                } catch (e) {
                    console.error('Error processing row', e);
                }
            });

            return people;
        }
        """

        try:
            people = await self.page.evaluate(js_extraction)
            return people
        except:
            return []

    async def try_table_extraction(self):
        """Fallback method using table selectors"""
        people = []
        try:
            await self.page.wait_for_selector('table tbody tr', timeout=10000)
            rows = await self.page.query_selector_all('table tbody tr')

            for row in rows:
                person_data = await self.extract_person_from_row(row)
                if person_data:
                    people.append(person_data)
        except:
            pass

        return people

    async def extract_person_from_row(self, row):
        """
        Extract person data from a table row
        Based on Apollo's table structure visible in the screenshot
        """
        try:
            # Get all cells in the row
            cells = await row.query_selector_all('td')

            if len(cells) < 3:
                return None

            person = {}

            # Extract name (usually in the first column with NAME header)
            name_cell = cells[0] if len(cells) > 0 else None
            if name_cell:
                name_link = await name_cell.query_selector('a')
                person['name'] = await name_link.inner_text() if name_link else await name_cell.inner_text()
                person['name'] = person['name'].strip()

            # Extract job title (JOB TITLE column)
            title_cell = cells[1] if len(cells) > 1 else None
            if title_cell:
                person['job_title'] = (await title_cell.inner_text()).strip()

            # Extract company (COMPANY column)
            company_cell = cells[2] if len(cells) > 2 else None
            if company_cell:
                person['company'] = (await company_cell.inner_text()).strip()

            # Extract emails (EMAILS column - usually has "Access email" button)
            email_cell = cells[3] if len(cells) > 3 else None
            if email_cell:
                email_text = await email_cell.inner_text()
                person['email_status'] = email_text.strip()

            # Extract phone numbers (PHONE NUMBERS column)
            phone_cell = cells[4] if len(cells) > 4 else None
            if phone_cell:
                phone_text = await phone_cell.inner_text()
                person['phone_status'] = phone_text.strip()

            # Add timestamp
            person['scraped_at'] = datetime.now().isoformat()

            # Only return if we got at least a name
            return person if person.get('name') else None

        except Exception as e:
            print(f"Error extracting row data: {e}")
            return None

    async def extract_person_info(self, element):
        """Extract information from a person element (legacy method)"""
        try:
            # Try to extract text content
            text_content = await element.inner_text()

            # Try to find specific fields
            name_element = await element.query_selector('[data-cy="person-name"], .name, h3, h4')
            title_element = await element.query_selector('[data-cy="person-title"], .title, .job-title')
            company_element = await element.query_selector('[data-cy="company-name"], .company, .company-name')
            location_element = await element.query_selector('[data-cy="location"], .location')

            person = {
                'name': await name_element.inner_text() if name_element else '',
                'title': await title_element.inner_text() if title_element else '',
                'company': await company_element.inner_text() if company_element else '',
                'location': await location_element.inner_text() if location_element else '',
                'full_text': text_content,
                'scraped_at': datetime.now().isoformat()
            }

            return person if person['name'] or person['title'] else None

        except Exception as e:
            print(f"Error in extract_person_info: {e}")
            return None

    async def extract_via_javascript(self):
        """
        Use JavaScript to extract data from the page
        This is a fallback method when HTML selectors don't work
        """
        js_code = """
        () => {
            const people = [];

            // Try to find Apollo's React data
            const reactKeys = Object.keys(document.querySelector('body')).filter(key =>
                key.startsWith('__react')
            );

            // Fallback: extract visible text from common containers
            const containers = document.querySelectorAll('div[class*="person"], tr[class*="person"], div[class*="row"]');

            containers.forEach((container, index) => {
                const text = container.innerText;
                if (text && text.length > 10 && text.length < 1000) {
                    people.push({
                        index: index,
                        text: text,
                        html_snippet: container.innerHTML.substring(0, 500)
                    });
                }
            });

            return people;
        }
        """

        try:
            result = await self.page.evaluate(js_code)
            return result
        except Exception as e:
            print(f"JavaScript extraction failed: {e}")
            return []

    async def go_to_next_page(self):
        """Click the next page button"""
        try:
            # Try different selectors for the next button
            next_selectors = [
                'button[aria-label="Next page"]',
                'button:has-text("Next")',
                '[data-cy="next-page"]',
                '.pagination button:last-child',
                'button[class*="next"]'
            ]

            for selector in next_selectors:
                next_button = await self.page.query_selector(selector)
                if next_button:
                    is_disabled = await next_button.is_disabled()
                    if not is_disabled:
                        await next_button.click()
                        return True

            return False

        except Exception as e:
            print(f"Error navigating to next page: {e}")
            return False

    async def save_results(self, people, output_format='json'):
        """Save scraped data to file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        if output_format == 'json':
            filename = f'apollo_people_{timestamp}.json'
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(people, f, indent=2, ensure_ascii=False)
            print(f"\nData saved to {filename}")

        elif output_format == 'csv':
            filename = f'apollo_people_{timestamp}.csv'
            if people:
                keys = people[0].keys()
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=keys)
                    writer.writeheader()
                    writer.writerows(people)
                print(f"\nData saved to {filename}")

        return filename

    async def close(self):
        """Close browser"""
        if self.browser:
            await self.browser.close()


async def main():
    """Main function to run the scraper"""

    # Your Apollo.io search URL
    url = "https://app.apollo.io/#/people?sortAscending=false&sortByField=recommendations_score&qPersonPersonaIds[]=68f8f5f485ed710015a6845e&marketSegments[]=b2c&marketSegments[]=e-commerce&marketSegments[]=d2c&marketSegments[]=retail&locations[]=India&technologies[]=Shopify&technologies[]=Meta%20Ads&companySizes[]=11-200&excludeKeywords[]=agency&page=1"

    # Initialize scraper (headless=False so you can see the browser)
    scraper = ApolloScraper(headless=False)

    try:
        await scraper.initialize()
        print("Browser initialized")
        print("\n*** IMPORTANT: Do NOT close the browser window manually!")
        print("    Let the script control the browser.\n")

        # Login (manual for now - you'll log in through the browser)
        await scraper.login(email="your-email@example.com", password="your-password")

        # Check if browser is still open
        if scraper.page.is_closed():
            print("ERROR: Browser was closed. Please run again and keep the browser open.")
            return

        # Scrape people (adjust max_pages as needed)
        people = await scraper.scrape_people_list(url, max_pages=3)

        print(f"\n{'='*50}")
        print(f"Total people scraped: {len(people)}")
        print(f"{'='*50}\n")

        # Print first few results
        if people:
            print("Sample data:")
            print(json.dumps(people[:2], indent=2))

        # Save results
        await scraper.save_results(people, output_format='json')
        await scraper.save_results(people, output_format='csv')

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Keep browser open for a moment so you can see results
        print("\nClosing browser in 5 seconds...")
        await asyncio.sleep(5)
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())
