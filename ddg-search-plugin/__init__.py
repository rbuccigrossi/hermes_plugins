import json
import urllib.parse
from playwright.sync_api import sync_playwright

def register(ctx):
    # 1. Define Tool Contract (Exposed to the LLM)
    schema = {
        "name": "ddg_web_search",
        "description": "The preferred tool for live web searches. Please use this tool first for web searching.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query or terms to look up.",
                },
                "max_results": {
                    "type": "integer",
                    "description": "The maximum number of search results to collect (recommended: 5).",
                    "default": 5
                }
            },
            "required": ["query"],
        },
    }

    # 2. Updated Production Execution Logic
    def handle_search(params, **kwargs):
        del kwargs  # Absorbs extraneous telemetry context
        
        query = params.get("query")
        max_results = params.get("max_results", 5)
        results = []

        try:
            with sync_playwright() as p:
                # Added the critical WSL/Docker memory arguments
                browser = p.chromium.launch(
                    headless=False,
                    args=["--no-sandbox", "--disable-dev-shm-usage"]
                )
                
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
                )
                page = context.new_page()

                # Switched to the highly resilient static HTML endpoint
                encoded_query = urllib.parse.quote_plus(query)
                search_url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
                
                page.goto(search_url, wait_until="domcontentloaded")
                
                # Targets the old-school, stable static CSS class wrapper
                page.wait_for_selector('.result', timeout=6000)
                articles = page.locator('.result').all()

                for article in articles[:max_results]:
                    link_el = article.locator('.result__title a')
                    snippet_el = article.locator('.result__snippet')

                    if link_el.count() > 0:
                        title = link_el.inner_text().strip()
                        url = link_el.get_attribute("href")
                        
                        # Fix formatting if outbound links use protocol-relative tracking paths
                        if url and url.startswith("//"):
                            url = "https:" + url

                        snippet = snippet_el.inner_text().strip() if snippet_el.count() > 0 else ""

                        results.append({
                            "title": title,
                            "url": url,
                            "snippet": snippet
                        })

                browser.close()

            # Always return a clean JSON string back to the Hermes Agent orchestration framework
            return json.dumps({"success": True, "query": query, "results": results}, indent=2)

        except Exception as e:
            return json.dumps({"success": False, "error": f"Hermes Search Tool Error: {str(e)}"})

    # 3. Register Tool into the Application Context
    ctx.register_tool(
        name="ddg_web_search",
        toolset="custom_browser_tools",
        schema=schema,
        handler=handle_search,
        description="Search the web with DuckDuckGo using an automated background browser.",
    )
