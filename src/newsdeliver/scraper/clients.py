from xmlrpc import client
from contextlib import contextmanager, asynccontextmanager
import httpx
from rich import print
from rich.prompt import Confirm
from newsdeliver.config import err_console

@asynccontextmanager
async def async_httpx_client():
    async with httpx.AsyncClient() as client:
        yield client


@asynccontextmanager
async def async_playwright_browser():
    
    import os
    try:
        from playwright.async_api import async_playwright
    except ImportError:
        err_console.print("\n The playwright python package is not installed.")
        yield

    browser = None
    async with async_playwright() as p:
        if not os.path.exists(p.chromium.executable_path):
            import time
            err_console.print("""\n Chrome driver is missing. \n python -m playwright install chromium -m. \n""")
            choice = Confirm.ask("Want to continue scraping without javascript support? [Y/N]: ", console=err_console)
            if choice:
                yield
                time.sleep(2)
            else:
                err_console.print(":warning: Cancelling")
                exit()
            
            
            
        try:
            browser = await p.chromium.launch()
            yield browser
        except Exception as e:
            raise
        finally:
            if browser: await browser.close()


