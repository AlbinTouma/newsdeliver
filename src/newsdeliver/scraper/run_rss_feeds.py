from queue import Queue
from dataclasses import dataclass
from threading import Thread
from .async_page import scrape_article_async
from .async_rss_feed import rss_worker_async
import asyncio
import httpx
from playwright.async_api import async_playwright
from newsdeliver.scraper.clients import async_httpx_client, async_playwright_browser
import json
import sys
import typer
from rich import print
from rich.console import Console
from newsdeliver.config import err_console
console = Console()


@dataclass 
class Counter:
    npages: int

    def increment(self):
        self.npages += 1


async def feed_producer(client, feed, queue):
    try:
        feed_urls: list[str] = await rss_worker_async(client, feed)
    except Exception as e:
        err_console.print(f":warning: [bold red]Failed to fetch rss feed: {e}")
        return

    for url in feed_urls:
        await queue.put(url)

async def article_consumer(client, browser, queue, counter):
    while True:
        url = await queue.get()
        try:
            result = await scrape_article_async(client, browser, url)
            if isinstance(result, Exception):
                raise Exception(result)

            result_json = json.dumps(result, ensure_ascii=False)
            console.print_json(result_json)
            
            counter.increment()

        except Exception as e:
            err_console.print(f"Error {e}", file=sys.stderr, flush=True)
        finally:
            queue.task_done()


