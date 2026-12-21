from bertopic import BERTopic
import hdbscan
from sentence_transformers import SentenceTransformer
import umap
from transformers import pipeline


def train_topic_model(docs, verbose: bool = True):
    """
    Train a topic model. Creates a topic model with embeddings, UMAP, HDBSCAN, and BERTopic.
    Fits model on list of text.
    Creates human readable labels by passing qwen as representation_model to topic_model. 
    Saves topic model as safetensors.
    """

    doc_text = [d.get('text') for d in docs]
    embeddings_model, embeddings = encode_sentences(docs=doc_text) 

    umap_model = UMAP_model()
    hdbscan_model = HDBSCAN_model()
    topic_model = BERTopic_model(embeddings_model, umap_model, hdbscan_model, verbose)
    topics, probs = topic_model.fit_transform(doc_text, embeddings)
    
    # Custom labels with openai 
    client = open_ai_client()
    representation_model = labeler(client) 
    topic_model.update_topics(doc_text, representation_model=representation_model)

    topic_model.save("topic-modelling-v1", serialization="safetensors")

