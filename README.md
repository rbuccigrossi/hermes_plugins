# Hermes Custom Plugins

This repository contains custom plugins for Hermes, designed to extend its capabilities with web searching and scraping.

## Plugins

### 1. ddg-search-plugin
A plugin that performs web searches on DuckDuckGo using Playwright. It provides the `ddg_web_search` tool, which is ideal for finding live information on the web.

### 2. playwright-scraper-plugin
A plugin that extracts the readable text content from a given web page URL using Playwright. It provides the `fetch_web_page_content` tool.

## Installation

To use these plugins in Hermes, follow these steps:

1.  **Activate the Hermes Python virtual environment:**
    Make sure you are working within the virtual environment used by your Hermes installation.

2.  **Install Playwright:**
    ```bash
    pip install playwright
    ```

3.  **Install Chromium:**
    ```bash
    playwright install chromium
    ```

4.  **Enable the plugins:**
    Ensure these plugin directories are in your Hermes plugins path and enabled in your Hermes configuration.

## Notes on Playwright Scraper Plugin

The `playwright-scraper-plugin` uses a persistent Chromium context to maintain state (like cookies or sessions if needed in the future). By default, it stores the browser profile at:

`/tmp/hermes_chrome_profile`

If you wish to make this profile more permanent or store it in a different location (e.g., your home folder), you can modify the `user_data_dir` path in `playwright-scraper-plugin/__init__.py`.
