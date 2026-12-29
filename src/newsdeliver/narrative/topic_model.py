""" 
BERTopic implements Embedding -> UMAP to reduce dimension -> HDBSCAN to cluster documents

Embedding
----------
BERTopic starts by transforming documents into numerical representations.
The default embedding model is all-MiniLM-L6-v2 for "english".


Clustering
----------
It's possible to use a different clustering method by chaing BERTopic hdbscan_model parameter to, for example, KMeans(n_cluster=50).
# !Note: BERTopic's HDBSCAN and UMAP  struggle with big data. HDBACAN can be sped up through GPU acceleration with cuML's cumulative HDBSCAN model: from cum.cluster import HDBSCAN.   
# BERTopic allows skipping UMAP all together by using bertopic.dimensionality Basedimensionality and passing an empty instance to BERTopic(umap_model=Basedimensionality())


"""

from bertopic import BERTopic

def create_topic_model(
        embedding_model,
        umap,
        hdbscan,
        language: str = None,
        top_n_words: int = 10,
        verbose=True):
    """
    params: 
        language: main language used in documents. Default sentence transformers model for language="english" is all-Mini-L6-v2 and language="multilingual" is paraphrapse-multilingual-MiniLM-L12-v2 sentence transformers model that supports 50+ languages. Language is not used if embedding_model is used.
        top_n_words: Number of words per topic to extract. Topics usually best represented by at most 10 words.
        """
    return BERTopic(
            language=language
            embedding_model=embedding_model,
            umap_model=umap,
            hdbscan_model=hdbscan,
            verbose=verbose
            )



