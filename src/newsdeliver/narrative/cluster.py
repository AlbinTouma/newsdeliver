
def hdbscan(min_cluster_size: int, metric: str, cluster_selection_model: str,
            prediction_data: bool):

    from hdbscan import HDBSCAN
    return HDBSCAN(
            min_cluster_size,
            metric, cluster_selection_model,
            prediction_data
            )

def k_means(n_cluster: int):
    from sklearn.cluster import KMeans
    return KMeans(n_cluster)


def agglomerative_clustering(n_clusters: int):

    from sklearn.cluster import AgglomerativeClustering
    return AgglomerativeClustering(n_clusters)


def cuML_HDBSCAN(
        min_samples: int, 
        gen_min_span_tree: bool =True,
        prediction_data: bool = True
        ):

    from cum.cluster import HDBSCAN
    return HDBSCAN(min_samples, gen_min_span_tree, prediction_data)
