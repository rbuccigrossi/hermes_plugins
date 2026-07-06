# Hermes Custom Plugins

This repository contains custom plugins for Hermes, designed to extend its capabilities with web searching and scraping.

## Plugins

### 1. ddg-search-plugin
A plugin that performs web searches on DuckDuckGo using Playwright. It provides the `ddg_web_search` tool, which is ideal for finding live information on the web.

### 2. playwright-scraper-plugin
A plugin that extracts the readable text content from a given web page URL using Playwright. It provides the `fetch_web_page_content` tool.

## Installation and Setup

Follow these steps to install and enable these plugins in Hermes:

### 1. Install Plugin Files
Copy or move the plugin directories into your Hermes plugins folder:

```bash
cp -r ddg-search-plugin ~/.hermes/plugins/
cp -r playwright-scraper-plugin ~/.hermes/plugins/
```

### 2. Activate the Hermes Virtual Environment
Navigate to your Hermes installation and activate the Python virtual environment:

```bash
cd ~/.hermes/hermes-agent
source .venv/bin/activate
```

### 3. Install Dependencies
With the virtual environment active, install Playwright and the Chromium browser:

```bash
pip install playwright
playwright install chromium
```

### 4. Enable the Plugins
To make Hermes recognize the plugins, you must explicitly register them under the `plugins.enabled` key in your Hermes configuration file (typically `~/.hermes/config.yaml`):

```yaml
plugins:
  enabled:
    - ddg-search-plugin
    - playwright-scraper-plugin
```

## Notes on Playwright Scraper Plugin

The `playwright-scraper-plugin` uses a persistent Chromium context to maintain state (like cookies or sessions). By default, it stores the browser profile at:

`/tmp/hermes_chrome_profile`

If you wish to make this profile more permanent or store it in a different location (e.g., your home folder), you can modify the `user_data_dir` path in `playwright-scraper-plugin/__init__.py`.
