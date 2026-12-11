from .async_rss_feed import rss_worker_async
from .async_page import scrape_article_async
from .run_rss_feeds import feed_producer, article_consumer, Counter
from .clients import async_httpx_client, async_playwright_browser
import asyncio
from newsdeliver.config import err_console
from rich import print


async def ingest_feeds(feed_urls: list[str], num_workers=4):
    queue = asyncio.Queue()
    counter = Counter(0)

    async with (async_httpx_client() as client, async_playwright_browser() as browser): 
        context = None
        if browser:
            context = await browser.new_context()
        try:
            workers = [
                asyncio.create_task(article_consumer(client, context, queue, counter))
                for _ in range(num_workers)
                ]

            await asyncio.gather(*(feed_producer(client, feed, queue) for feed in feed_urls))
            await queue.join()
            for w in workers:
                w.cancel()

        except Exception as e:
            err_console.print("Error in main",  e)
            return

        finally:
            if context:
                await context.close()


async def scrape_articles(url: list[str], num_workers=4):
    async with (async_httpx_client() as client, async_playwright_browser() as browser): 
        context = None
        if browser:
            context = await browser.new_context()
        try:
            for u in url:
                result = await scrape_article_async(client, context, u)
                print(result)
        except Exception as e:
            raise Exception(e)
        finally:
            await browser.close()
