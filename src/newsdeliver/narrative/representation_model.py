"""
c-TF-IDF representations give us a set of words that describe a collection of documents.
They are keywords that can be used to fine-tune the topic representation alongside a set of representative documents which make LLMs feasible in production.


There's roughly two types of models for enhancing text representation: non-generative and generative models. Non-generative modelst focus on enhancing keywords in topic representations while generative models attempt to label or summarise topics.

We can pass topic label keywords and a few representative documents to LLM. Benefit of doing this is we can describe topics with few docs. 

Defaults:
    PROMPT: Representation_model.default_prompt uses defaults generated after training and can be accessed topic_model.representation_model.prompts. 
    NUMBER OF DOCUMENTS: Number of representative docs passed to the LLM is by default 4. This number can be increased with nr_docs parameter.
    DIVERISTY: Some docs may be near duplicates. The diversity param in each LLM ensures we select only documents that are sufficiently diverse. It takes value 0-1. Default 0.1. 
    DOC_LENGTH: Sets length of each document. If a document is longer it will be truncated. If set to None entire document is passed. Length changes depending on what constitutes a token in the tokenizer param aka "whitespace" means 150 doc_length is 150 words.
    TOKENIZER: Tokenizer calculates how to split doc into segments used to count length of a document.
        'char': Doc split into characters used to adhere to doc_length
        'whitespace': Doc split into words split by whitespace. Truncated depending on doc_length.
        'vectorizer': Internal CountVectorizer used to tokenize doc. Tokens counted and compared to document_length.


BERTopic.representation accepts following models:
    MaximalMarginalRepresention
    PartOfSpeech
    KeyBERTInspired
    ZeroShotClassification
    TextGeneration with HuggingFace
    Cohere
    OpenAI
    LangChain
    LiteLM
    LlamaCPP





"""

import openai
from bertopic.representation import OpenAI as TopicLabeler

PROMPT = """
    Keywords: [KEYWORDS]
    Sample documents: 
    [DOCUMENTS]

    Write a 1 sentence summary (max 20 words) using only facts from the samples.
"""


def transformer_representation_model(model_name: str = "google/flan-t5-base"):
    from transformers import pipeline
    from bertopic.representation import TextGeneration
    generator = Pipeline('text2text-generation', model=model_name)
    representation_model = TextGeneration(generator)
    return representation_model



def openai_ollama(
        base_url: str ="http://localhost:11434/v1", 
        api_key: str ="ollama", 
        model: str ="qwen2.5:3b",
        chat: bool = True,
        nr_docs: int = 3,
        doc_lenght: int = 150,
        tokenizer: str = "whitespace"
        ):

    client = openai.OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    return TopicLabeler(
            client,
            model=model,
            prompt=PROMPT,
            chat=chat,
            nr_docs=nr_docs,
            doc_length=doc_length,
            tokenizer=tokenizer,
            )











