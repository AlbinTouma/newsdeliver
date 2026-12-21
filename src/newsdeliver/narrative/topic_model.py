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
import hdbscan
import umap



class TopicModel:
    def __init__(self,
                 n_neighbours: int =7, 
                 n_components: int =5, 
                 min_dist: float =0.0,
                 umap_metric: str ="cosine",
                 random_state=42,
                 min_cluster: int =15,
                 min_samples: int =1,
                 metric: str = "euclidean",
                 prediction_data: bool = True
    ):


        self.umap_model = umap.UMAP(
                n_neighbors=n_neighbours, 
                n_components=n_components, 
                min_dist=min_dist, 
                metric=umap_metric, 
                random_state=random_state
                )

        self.hdbscan_model = hdbscan.HDBSCAN(
                min_cluster_size=min_cluster, 
                min_samples=min_samples,
                metric=metric,
                prediction_data=prediction_data
                )


    def BERTopic_model(
            self, 
            language: str = None,
            top_n_words: int = 10,
            verbose=True):
        """
        params: 
            language: main language used in documents. Default sentence transformers model for language="english" is all-Mini-L6-v2 and language="multilingual" is paraphrapse-multilingual-MiniLM-L12-v2 sentence transformers model that supports 50+ languages. Language is not used if embedding_model is used.
            top_n_words: Number of words per topic to extract. Topics usually best represented by at most 10 words.
            """
        return BERTopic(
                embedding_model=embedding_model,
                umap_model=self.umap_model,
                hdbscan_model=self.hdbscan_model,
                verbose=verbose
                )



