import json
import re
import os
from playwright.sync_api import sync_playwright

def register(ctx):
    # 1. Define Tool Contract
    schema = {
        "name": "fetch_web_page_content",
        "description": "Navigates to a specific URL using Playwright and extracts the readable body text content.",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The exact absolute HTTP/HTTPS URL of the webpage to scrape.",
                },
                "max_chars": {
                    "type": "integer",
                    "description": "Optional maximum number of characters to return to prevent context overflow. Defaults to 8000.",
                    "default": 8000
                }
            },
            "required": ["url"],
        },
    }

    # 2. Define Scraping Logic
    def handle_scrape(params, **kwargs):
        del kwargs
        
        url = params.get("url")
        max_chars = params.get("max_chars", 8000)

        # Basic URL validation fallback
        if not url.startswith(("http://", "https://")):
            return json.dumps({"success": False, "error": "Invalid URL protocol. Must start with http:// or https://"})

        try:
            with sync_playwright() as p:
                context = p.chromium.launch_persistent_context(
                    headless=False,
                    user_data_dir="/tmp/hermes_chrome_profile",
                    args=["--no-sandbox", "--disable-dev-shm-usage"],
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                    viewport={"width": 1280, "height": 800}
                )

                page = context.new_page()

                # Remove webdriver object
                page.add_init_script("delete Object.getPrototypeOf(navigator).webdriver")

                # Set a reasonable 15-second timeout for heavy pages
                page.goto(url, wait_until="domcontentloaded", timeout=15000)
                
                # Give dynamic JS a brief moment to render essential text elements
                page.wait_for_timeout(1000)

                # Remove non-visible or junk elements that pollute LLM context
                page.evaluate("""() => {
                    const junkSelectors = ['script', 'style', 'noscript', 'nav', 'footer', 'iframe', 'header'];
                    junkSelectors.forEach(selector => {
                        document.querySelectorAll(selector).forEach(el => el.remove());
                    });
                }""")

                # Extract remaining text from body element
                raw_text = page.locator("body").inner_text()

                # Clean up formatting: compress multiple spaces and newlines
                clean_text = re.sub(r'\n+', '\n', raw_text)
                clean_text = re.sub(r'[ \t]+', ' ', clean_text).strip()

                # Truncate to safety threshold if necessary
                if len(clean_text) > max_chars:
                    clean_text = clean_text[:max_chars] + "\n\n[... Content truncated by scraper tool to protect context length ...]"

                # Extract page title for metadata tracking
                page_title = page.title()

                context.browser.close()

            return json.dumps({
                "success": True,
                "url": url,
                "title": page_title,
                "content": clean_text
            }, indent=2)

        except Exception as e:
            return json.dumps({"success": False, "error": f"Failed to scrape webpage: {str(e)}"})

    # 3. Register Tool into Context
    ctx.register_tool(
        name="fetch_web_page_content",
        toolset="custom_browser_tools",  # Groups nicely with your search tool
        schema=schema,
        handler=handle_scrape,
        description="Scrape and read full text content from a webpage URL.",
    )
