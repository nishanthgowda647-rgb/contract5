from playwright.sync_api import sync_playwright

def scrape_competitor(url):
    """
    Scrapes text using a headless browser.
    Optimized for Render Free Tier (Blocks images/fonts to save RAM).
    """
    try:
        with sync_playwright() as p:
            # Launch with memory-saving flags
            browser = p.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'] 
            )
            
            # Create context with a standard user agent
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            )
            
            # BLOCK images, media, and fonts to speed up loading
            page = context.new_page()
            page.route("**/*", lambda route: route.abort() 
                if route.request.resource_type in ["image", "media", "font", "stylesheet"] 
                else route.continue_()
            )

            try:
                # Set a strict 30s timeout for the page load itself
                page.goto(url, timeout=30000, wait_until="domcontentloaded")
            except Exception:
                # If it times out, we continue and try to read whatever loaded
                pass
            
            # Clean and Extract Text
            content = page.evaluate("""() => {
                // Remove junk elements
                const junk = document.querySelectorAll('script, style, nav, footer, iframe, .ad, .cookie-banner, .popup, aside');
                junk.forEach(el => el.remove());
                return document.body.innerText;
            }""")
            
            title = page.title()
            
            # Simple price extraction
            price = "Not Found"
            import re
            # Look for currency symbols followed by numbers
            price_match = re.search(r'[\$₹€£]\s?[\d,]+', content)
            if price_match:
                price = price_match.group(0)

            browser.close()
            
            return {
                'title': title,
                'price_text': price,
                'raw_text': content.strip()
            }
            
    except Exception as e:
        print(f"Scraping Error: {e}")
        return None