from .extractive_summary import lex_rank_summary 


# This module extracts narratives from output data.
# There are two options, newsdeliver implements opt 1 because rss feeds aren't time sensitive:
    # 1)  First create summaries and save to file. Then, vectorize -> UMAP -> HBDSCAN -> Extractive summary on cluster/or LLM  -> report
    # 2)  Create summaries -> Buffer (limit 500 articles or set buffer to build up 60 min) -> vectorize -> UMAP -> HBDSCAN -. cluster/LLM  -> report



def cluster_docs(docs):
    """Implements HBDSCAN clustering"""
    pass
