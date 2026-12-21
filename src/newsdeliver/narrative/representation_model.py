"""

c-TF-IDF representations give us a set of words that describe a collection of documents.
They are keywords that can be used to fine-tune the topic representation alongside a set of representative documents which make LLMs feasible in production.

There are two types of models for enhancing text representation: non-generative and generative models. 
Non-generative modelst enhance keywords in topic representations and generative models attempt to label or summarise topics.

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

The default representation model implemented by BERTopic is BagOfWords
representation and weighting with c-TF-IDF.

BERTopic.representation accepts following models:
    MaximalMarginalRepresention
    PartOfSpeech
    KeyBERTInspired
    ZeroShotClassification
    TextGeneration with HuggingFace
    OpenAI
    Cohere
    LangChain
    LiteLM
    LlamaCPP

https://maartengr.github.io/BERTopic/getting_started/representation/representation.html#keybertinspired
https://maartengr.github.io/BERTopic/getting_started/representation/representation.html


"""

def keybert_inspired() -> KeyBERTInspired:
    """
    KeyBERT helps us fine-tune topics generated with c-TF-IDF based on the
    semantic relationship between keywords and set documnets in each cluster.
    Centroid-based techniques do not take structure of cluster into account.
    Instead, KeyBERT creates a set of representative documents per topic and use
    those as our updated topic embedding. The similarity between c-TF-IDF
    keywords and topic embedding is calculated using same embedding model that
    embedded documents.

    [1] Topic n -> Extract candidate keywords per topic based on c-TF-IDF scores
    and extract representative documents.
    [2] Embed candidate keywords and embed representative documents
    [3] Compare embedded keywords with embedded documents.
    
    Default: meat|organic|food|beef -> 
    KeyBERTInspired: organic|meat|foods|crops|beef|produce|food|diet|cows|eating 
    """
    from bertopic.representation import KEYBERTInspired
    from bertopic import BERTopic
    
    representation_model = KEYBERTInspired()
    return representation_model


def parts_of_speech(lang: str = "en_core_web_sm", pos_pattern: list[str] = None):
    """
    Candidate topics do not take into account a keyword's part of speech since
    extracting noun-phrases from all documents is expensive. We can use c-TF-IDF
    to perform parts of speech on subset of keywords and docments that best
    represent a topic.
    
    Topic n -> Candidate Keyword -> Docs containing >=1 keyword -> POS matcher
    on those documents to generate new candidate keywords -> Sort keywords by
    their c-TF-IDF value.

    BERTopic uses Spacys POS module to see whether docs with >=1 keyword matches
    the default rules-based matching set by the module's DEFAULT_PATTERNS.

    Default: meat|organic|food|health|immune|system|your|cells ->
    PartOfSpeech:  meat|organic|food|health|immune|system|cells

    Inputs:
        lang: String, default is "en_core_web_sm"
        pos_pattern: List of POS patterns ie [[{"POS": "ADJ", {"POS": "NOUN"}],
        [{"POS": "NOUN", {"POS": "ADJ"}], 
    """
    return PartsOfSpeech(lang, pos_patterns)

def maximal_marginal_relevance(diversity: int =0.3):
    """
    When calculating weights of keywords we don't take into account that words
    like "car" and "cars" represent same information and are reduntant. Maximal
    Marginal Relevance (MRR) decreases reduncancy and improves diversity of
    keywords. MMR considers similarity of keywords with document and similarity
    of already selected keywords.
    """
    from bertopic.representation import MaximalMarginalRelevance
    return MaximalMarginalRelevance(diversity=diversity)

def zero_shot_classification(candidate_labels: list[str], 
                             model: str ="facebook/bart-large-mnli"
                             ):
    """
    Users who already have a set of candidate labels can use zero-shot
    classification to assign labels to topics.
    Feed model list of candidate labels. If keywords from c-TF-IDF is similar to
    label it is assigned to the label else c-TF-IDF keywords are kept.
    Input:
        List[str] as candidate labels. 
        model: str
    Output:
        ZeroShotClassification
    """
    if candidate_labels or model is None:
        raise ValueError("Candidate labels or model cannot be None")

    from bertopic.representation import ZeroShotClassification
    return ZeroShotClassification(candidate_labels, model=model)



def transformer_text_generation(model_name: str = "google/flan-t5-base"):
    from transformers import pipeline
    from bertopic.representation import TextGeneration
    generator = Pipeline('text2text-generation', model=model_name)
    representation_model = TextGeneration(generator)
    return representation_model


PROMPT = """
        Keywords: [KEYWORDS]
        Sample documents: 
        [DOCUMENTS]
        Write a 1 sentence summary (max 22 words) using only facts from the samples.
        """
def openai_ollama(
        base_url: str ="http://localhost:11434/v1", 
        api_key: str ="ollama", 
        model: str ="qwen2.5:3b",
        chat: bool = True,
        nr_docs: int = 3,
        doc_lenght: int = 150,
        tokenizer: str = "whitespace"
        prompt: str = PROMPT
        ):
      
    import openai
    from bertopic.representation import OpenAI as TopicLabeler


    client = openai.OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    return TopicLabeler(
        client,
        model=model,
        prompt=prompt,
        chat=chat,
        nr_docs=nr_docs,
        doc_length=doc_length,
        tokenizer=tokenizer,
        )


REPRESENTATION_MODELS = {
        "MaximalMarginalRepresention": maximal_marginal_representation(),
        "PartsOfSpeech": parts_of_speech(),
        "KEYBERTSInspired": keyberts_inspired(),
        "ZeroShotClassification": zero_shot_classification(),
        "TransformerTextGeneration", transformer_text_generation(),
        "OpenAI": openai_ollama(),
        }


def chain_models(**args, **kwargs):
    """
    Models use candidate topics as generated by c-TF-IDF to furhter fine-tune
    topic representations. You can chain these models to improve keywords before
    passing them to OpenAI. For example, you can pass c-TF-IDF to
    MaximalMarginalRelevance to improve keywords and then give these to OpenAI.

    Representation models are chained by creating each representation models and
    then adding classes to a list: 
        representation_models = [OpenAI(), MaximalMarginalRelevance()]

    Input:
        Args takes names of representation models, calls each function
    to create model and passes them to list.
        Kwargs takes arguments for functions
    Output: list containing representation models.
    """
    pass



