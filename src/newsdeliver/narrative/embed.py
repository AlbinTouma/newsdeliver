"""
Embedding
----------
BERTopic starts by transforming documents into numerical representations.
The default embedding model is all-MiniLM-L6-v2 for "english".

SentenceTransformer: 
    Use from sentence_transformers SentenceTransformer 
    Load a different embedding model and pass it to BERTopic's embedding_model parameter.

Model2Vec: 
    Alternatively, use from model2vec StaticModel to load any of Model2Vec's models.

HuggingFace: 
    To use any model on HuggingFace use pipeline: 
    transformers import Pipeline.
    embedding_model = pipeline("feature-extraction", model="distillbert-base-cased")


Gensim with FastText (works with shorter documents since word embeddings pooled):
    import gensim.downloader as api
    ft = api.load("fasttext-wiki-news-subwords-300")

There's a tonne more including API calls to OpenAI. Might support this feature in future.

Source:    https://maartengr.github.io/BERTopic/getting_started/embeddings/embeddings.html

"""

def sentence_transformer(model: str):
    from sentence_transformers import SentenceTransformer 
    return SentenceTransformer(model)

def model_2_vec(model: str = "minishlab/potion-base-8M"):
    from model2vec import StaticModel
    return StaticModel.from_pretrained(model)

def hugging_face(model: str):
    print(model)
    from transformers.pipeline import pipeline
    return pipeline('feature-extraction', model)

def gensim_embed(model: str =  "fasttext-wiki-news-subwords-300"):
    print(model)
    import gensim.downloader as api
    return api.load(model)

def fast_embed(model: str ="BAII/bge-small-en-v1.5"):
    print(model)
    from bertopic.backend import FastEmbedBackend
    return FastEmbedBackend(model)


EMBEDDING_MODELS = {
        "SentenceTransformer": sentence_transformer,
        "Model2Vec": model_2_vec,
        "Hugginface": hugging_face,
        "Gensim": gensim_embed,
        "FastEmbed": fast_embed,
        }



class EmbedText:

    def choose_sentence_model(backend: str, model: str = None):
        """Pick an embedding model. Pick a model and choose between backends: SentenceTransformer, Model2Vec, HuggingFace, Gensim, and FastEmbed models."""
        
        try:
            case model:
                embedding_model = EMBEDDING_MODELS.get(backend)(model)
            else:
                embedding_model = EMBEDDING_MODELS.get(backend)()
        except Exception as e:
            print(e)
