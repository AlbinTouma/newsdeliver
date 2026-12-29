

"""
----------
Embedding transforms documents into numerical representations.
An embedding library handles tokenization, matrix lookup, nad pooling. 
Choosing the right library simply comes down to where compute lives and how much
control is required.

Zero local GPU/CPU:
openai, cohere, voyageai.
Send raw strings over HTTPS and return clean, pooled and normalised vectors.

Local open-weights models
sentence-transformers
Load the right tokenizer, pooling rule, and normalisation flag automatically for
Hugging Face models.

Fast CPU inference
fastemed
Run quantized ONNX embedding models locally on CPU.

Fine architectural control
Hugging Face transformers
Expose the full [seq_len, hidden_size] matrix before pooling to inspect
token-level vectors or write custom pooling.

Things to keep in mind.

1. Check the models max_seq_length
Small models like all-MiniLM-L6-v2, 384 dims truncate text after 256 tokens.
Multi-paragraph models require long-context models 512, 8,192 tokens like
nomic-embed-text-v1.5 or bge-m3.

2. Match language
English-only models scramble non-English text. Multilingual model such as
BAAI/bge-m3 or infloat/multinlugual-e5-large.

3. Task prefixes
Models like E5 require a prefix on every string for example "clustering" or
"passage" so model arranges its embedding space for grouping rather than
question answering.

BERTopic's default embedding model is all-MiniLM-L6-v2 for "english".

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

You can also call OpenAI API to embed text. Possible future feature.
Source:    https://maartengr.github.io/BERTopic/getting_started/embeddings/embeddings.html
"""


"""
Embedding

Example:
"The river bank overflowed"

1) Subwords are tokenized: string -> token IDs. 

    [ [CLS], "the", "river", "bank", overflow", "##ed", "[SEP]"] -> [101, 1996, 2314, 2924, 24109, 2098, 102 ]

2) Vector lookup pulls each id from embedding table and adds a position vector so
model knows river comes before bank.

Inside every embedding model is Token Embedding Table with shape [Vocabulary
Size, Hidden Size]. This is a giant learned matrix. Every row is a word/subword
that the model knows. Each model comes with a hidden size, the number of
columns. 

If a model knows 30,000 word/subwords and describes each with 768 columns that table is [30,000 x 768].
The token ids act like row numbers in that table:


    Token ids [
                101, --> Row 101 [CLS]           |0.12, -0.45, 0.08
                1996,--> Row 1996 "the"     ==>  |0.04, 0.19, -0.31
                2314, --> Row 2314 "river"       |0.33, 0.02, 0.60
                ....
            ]

The embedding model starts its training with random numbers. You feed the model
millions of sentences and during training, the model plays millions of fill
in the blanks games and nudges the numers in specific rows so words used in
similar contexts end up in similar row numbers. 

Each number is a float32 or float16 that represents how strongly that token activates a specific neural
circuit in the next layer. Col412 =0.42 is meaningless to us, but compared to
another token (dot product or cosine similarity) it tells us whether two tokens
activate the same combination of cirucits. If cat and dog both produce +0.8 on
circuit A and -0.3 on circuit B then the transformers treat them similarly. Most
columns are a blend of dozens of overlapping ideas. When predicting missing words a model only cares about relative angles (dot products)
between rows. This means any rotated version of this grid works.

If a row is a word/subword, then, what is a column? 

Each column is a trait that describes your word. Humans don't label these
columns as "vehicle" or "animal". 

Instead, the model encodes concepts as directions across many columns at once (this process is called
superposition). Moving diagnoally +X and +Y together gives you a brand new
direction and in 768 columns there are millions of diagnoal directions pointing
away from the center. The concept "Royalty" isn't stored in a single column it's
a combination of high Col 0 and high Col 1 (+0.80, +0.60). 

One column has many meanings (polysemanticity). We can't tell by
looking at a raw column number which concept it refers to. Researchers discover
what a column or direction blends together by running thousands of test texts
through the model and inspecting which inputs light it up. 

    Concept | Cal 0 (X) | Col 1 (Y) | When you inspect Col 0 alone
    Python code | +0.95 | 0.10 |  Fires strongly on Col 0
    Renaissance art | +0.92 | -0.35 | Strongly on Col 0 
    Tax Law | -0.88 | -0.45 | Fires negative on Col 0
    Cat breed | -10, +0.98 | Ignores Col 0

Python concepts and Renaissance both fire on Col 0. In ordinary text we rarely
talk about the two concepts simultaneously, so model reuses Col 0 for both
without getting confused, relying on Col 1 to tell them apart (+0.10 vs -0.35).

3) Matrix changes with every sentence when embedding text

The number of rows changes with every sentence. A 20 token sentence builds a 20,
768 matrix. Each column in the matrix is a learned abstract dial such as geography, tone,
grammar. A second small table of [Max length, 768] adds row 0 to the first token, row 1
to the second and so on to keep the shape [9, 768] while encoding words.

4) Self-attention: 

[7, 858] -> [7,788] each token atends to other token so bank attends river and overlofw pulling its vector away from financial terms toward geography.

5) Pooling 

HDBSCAN needs one row per sentence rather than 7 rows.
Pooling takes the matrix of [7,768] --> creates a Vector of 768 dimension.

6) L2 Normalisation

L2 normalisation [768] -> unit-length 768 dividng the vector by Euclidean length
scales it to to 1.0 placing every sentence of surface where cosine similarity
and Euclidean distance aligns cleanly.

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


def choose_sentence_model(backend: str = "SentenceTransformer", model: str = None):
    """Pick an embedding model. Pick a model and choose between backends: SentenceTransformer, Model2Vec, HuggingFace, Gensim, and FastEmbed models."""
    try:
        case model:
            embedding_model = EMBEDDING_MODELS.get(backend)(model)
        else:
            embedding_model = EMBEDDING_MODELS.get(backend)()
    except Exception as e:
        print(e)
