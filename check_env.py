import importlib
import sys

modulos = ["playwright", "lxml", "pydantic", "pydantic_settings", "sqlalchemy",
           "tenacity", "pandas", "openpyxl", "dotenv", "typer", "flask", "structlog"]

print(f"Python {sys.version.split()[0]}")
for m in modulos:
    try:
        importlib.import_module(m)
        print(f"  OK   {m}")
    except ImportError:
        print(f"  FALTA {m}")

from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com")
    print("Playwright OK, título:", page.title())
    browser.close()