import argparse
import asyncio
import sys
from newsdeliver.scraper import main, get_article
from newsdeliver.narrative import lex_rank_summary, cluster_with_BERTopic
import json

parser = argparse.ArgumentParser(prog="Newsdeliver", description="Newsdeliver is a news curator tool for building a corpus of news.")
parser.add_argument("-url", type=str, dest="feed_urls", nargs="+")
parser.add_argument("-article_url", type=str, dest="article_url", nargs="+")
parser.add_argument("-summarise", dest="summarise", nargs="?", type=argparse.FileType('r'), default=None, const=sys.stdin, help="Create extractive summaries")
parser.add_argument("-cluster", dest="cluster", nargs="?", type=argparse.FileType('r'), default=None, const=sys.stdin, help="Topic modelling")

args = parser.parse_args()

def main():

    if args.article_url:
        asyncio.run(get_article(args.article_url))

    if args.feed_urls:
        asyncio.run(main(args.feed_urls))

    if args.summarise is not None:
        if sys.stdin.isatty() or args.summarise is not sys.stdin:
            parser.error("-summarise requires piped input")

        for line in args.summarise:
            doc = json.loads(line)

            doc['summary'] = lex_rank_summary(doc.get('text', str))
            print(doc.get('summary', str))

    if args.cluster is not None:
        if sys.stdin.isatty() or args.cluster is not sys.stdin:
            parser.error("-cluster requires piped input")

        docs = []
        for line in args.cluster:
            doc = json.loads(line)
            docs.append(doc)

        topics, doc_info = cluster_with_BERTopic(docs)
        print(topics)
        print(doc_info.columns)
        print(doc_info[["Document", "Topic", "Name"]])




    sys.exit()

if __name__ == "__main__":
    main()
