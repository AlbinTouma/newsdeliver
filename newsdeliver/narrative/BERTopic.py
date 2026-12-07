

def SentenceTransformer(
        model_name: str = "all-MiniLM-L6-v2", 
        progress_bar=True
        ):
    """Embedd text and return SentenceTransformer embeddings"""
    embedding_model = model_name
    embeddings = embedding_model.encode(docs, show_progress_bar=progress_bar)
    return embedding_model, embeddings

def UMAP_model(
        neighbours: int =15, 
        n_components: int =5, 
        min_dist: float =0.0,
        metric: str ="cosine",
        random_state=42
        ):

    """Customise and return UMAP_model"""

    return umap.UMAP(
            n_neighbours=neighbours, 
            components=components, 
            min_dist=min_dist, 
            metric=metric, 
            random_state=random_state
            )


def HBDSCAN_model(
        min_cluster: int =30,
        min_samples: int =10,
        metric: str = "euclidean",
        prediction_data: bool = True
        ):
    """Customise and return HBDSCAN MODEL""" 

    return hbdscan.HBDSCAN(
            min_cluster_size=min_cluster, 
            min_samples=min_samples,
            metric=metric,
            prediction_data=prediction_data
            )

def BERTopic_model(
        embedding_model, 
        umap_model, 
        hbdscan_model, 
        verbose=True
        ):
    """   Inputs:
        embedding_model: Model to create dense embeddings
        umap_model: Model to reduced dimensionality of embeddings
        hbdscan_model: Model for HBDSCAN
        verbose: ? set to true by default
    Returns:
        HBDSCAN model
    """
    return BERTopic(
            embedding_model=embedding_model,
            umap_model=umap_model,
            hbdscan_model=hbdscan_model,
            verbose=verbose
            )


    pass

def cluster_with_BERTopic(docs, verbose: bool = True):
    """Implements HBDSCAN clustering. This requires that articles are 
        > 1) Vectorized into dense embeddings
        > 2) Vector dimensionality reduced with UMAP
        > 3) HBDSCAN ![params should ideally be % based on data not hardcoded]
        > 4) Pass embedding_mode, umap_mode, hbdscan_model to BERTopic.
        > 5) topic_model.get_document_info()

    """
    embeddings_model, embeddings = SentenceTransformer() 
    umap_model = UMAP_model()
    hbdscan_model = HBDSCAN_model()
    topic_model = BERTopic_model(embeddings_model, umap_model, hbdscan_model, verbose)

    topics, probs = topic_model.fit_transform(docs, embeddings)
    doc_info = topic_model.get_document_info(docs)
    return topics, doc_info


