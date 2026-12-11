import typer
from typing import Annotated
import asyncio
from newsdeliver.scraper import ingest_feeds
from rich import print
import asyncio
from newsdeliver.config import err_console

app = typer.Typer()


@app.command()
def ingest(url: list[str]):
    """Intest url can refer to rss feeds or articles
    A) Seed all rss_feed urls.
    B) Scrape rss_feeds and articles
    C) Scrape specific articles
    """

    try:
        asyncio.run(ingest_feeds(url))
    except Exception as e:
        err_console.print(f"Unexpected error {e}")

        
@app.command()
def process(file: str):
    pass


