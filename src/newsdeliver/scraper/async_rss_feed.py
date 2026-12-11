# First step is a worker that parses RSS feeds spits out urls for a worker to schedule.
from concurrent.futures import ThreadPoolExecutor, as_completed
from io import BytesIO
import feedparser
import httpx
from collections.abc import Generator
from googlenewsdecoder import gnews_decoder_async
import asyncio
import sys


async def get_feed(client, url):
    """Make a httpx call to rss feed and return response.content"""
    try:
        response = await client.get(url)
        return response.content
    except Exception as e:
        raise Exception(f'Error fetching feed: {e}')


def parse_rss_feed(response) -> list[str]:
        """
                Parses the RSS feed and returns the links of the articles.
                params:
                    response: httpx.Response - The response object from the RSS feed request
                returns:
                    list[str] - A list of links for each article in the RSS feed
        """
        try:
            feed= feedparser.parse(BytesIO(response.content))
            return [item['link'] for item in feed['entries']]
        except Exception as e:
            raise Exception("Error", e)


def stream_parse_rss_feed(response) -> Generator[str, None, None]:
        """
                Parses the RSS feed and yields the links of the articles.
                params:
                    response: httpx.Response - The response object from the RSS feed request
                yields:
                    str - The link of each article in the RSS feed
        """
        try:
            feed= feedparser.parse(BytesIO(response.content))
            for item in feed['entries']:
                yield item['link']
        except Exception as e:
            raise Exception("Error", e)


async def decode_rss_links(url: list[str] | str) -> str | list[str]:
        """Decodes urls from Google RSS feed. Returns decoded url if successful, otherwise returns the original url.
        params:
            url: str - The url to decode
        returns:
            str - The decoded url or the original url if decoding fails
        """
        decoded: list[dict] = await gnews_decoder_async(url)

        if isinstance(decoded, dict):
            if decoded.get('decoded_url'):
                return decoded.get('decoded_url')
        
        if isinstance(decoded, list):
            decoded_list = [d.get('decoded_url') for d in decoded if d.get('success') == True]
            if len(decoded_list) <= 0:
                raise Exception("No Google news were decoded")

            return decoded_list
            

async def rss_worker_async(client, url: str) -> list[str]:
    """Worker fetches and parses an rss feed, and returns article urls.
    params:
        url: str - The url of the rss feed
    returns:
        list[str] - A list of links for each article in the RSS feed
    """
    try:
        response = await client.get(url)
        rss_feed: list[str] = await asyncio.to_thread(parse_rss_feed, response)
        
        if url.startswith("https://news.google.com/rss"):
            decoded_urls = await decode_rss_links(rss_feed)
            return decoded_urls
        


        return rss_feed
    
    except Exception as e:
        print(f'Error at {url}: {e}', file=sys.stderr, flush=True)




