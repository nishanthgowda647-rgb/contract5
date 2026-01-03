import time
from playwright.sync_api import sync_playwright

def scrape_competitor(url):
    """
    Scrapes a target URL for title, pricing information, and main text content.
    Returns a dictionary or raises an Exception.
    """
    data = {
        "title": "Unknown",
        "price_text": "Not Found",
        "content_summary": "",
        "raw_text": ""
    }

    try:
        with sync_playwright() as p:
            # Launch browser (headless=True for server)
            browser = p.chromium.launch(headless=True)
            
            # Create context with a realistic User-Agent to avoid basic blocks
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()

            # Go to URL with a timeout
            print(f"Scraping: {url}")
            page.goto(url, timeout=60000, wait_until="domcontentloaded")
            
            # Wait a moment for dynamic JS (React/Vue) to hydrate
            page.wait_for_timeout(2000)

            # 1. Extract Title
            data["title"] = page.title()

            # 2. Intelligent Pricing Extraction (heuristic)
            try:
                # Try to find elements containing '$' (basic regex locator)
                price_element = page.locator("text=/$[0-9]+/")
                if price_element.count() > 0:
                    data["price_text"] = price_element.first.inner_text()
            except:
                pass

            # 3. Advanced Cleaning (The Upgrade)
            # Remove navs, footers, ads, and sidebars BEFORE extracting text
            content = page.evaluate("""() => {
                const junk = document.querySelectorAll('script, style, nav, footer, iframe, .ad, .cookie-banner, .popup, aside');
                junk.forEach(el => el.remove());
                
                // Get readable content
                return document.body.innerText;
            }""")

            # Clean whitespace
            clean_text = " ".join(content.split())
            
            # Limit context to 10,000 chars (approx 2.5k tokens) for efficiency
            data["raw_text"] = clean_text[:10000] 
            data["content_summary"] = clean_text[:300] + "..."

            browser.close()
            return data

    except Exception as e:
        print(f"Scraping Error: {e}")
        return None