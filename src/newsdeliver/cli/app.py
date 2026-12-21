import typer
from typing import Annotated
import asyncio
from newsdeliver.scraper import ingest_feeds
from rich import print
import asyncio
from newsdeliver.config import err_console
from newsdeliver.narrative import train_topic_model 
import json
from typing import Annotated, Optional
import sys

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
        err_console.print(f"{e}")

        
@app.command()
def process(file: Annotated[Optional[str], typer.Argument()] = None):
    data = []
    if file is None:
        if not sys.stdin.isatty():
            raw = sys.stdin.read().strip()
            lines = raw.splitlines()
            for line in lines:
                dict_obj = json.loads(line)
                data.append(dict_obj) 

    train_topic_model(data)


