from newsdeliver.narrative.topic_model import TopicModel
import hdbscan
from bertopic import BERTopic


def test_topics():
    topic_model = TopicModel()
    assert isinstance(topic_model.hdbscan_model, hdbscan.HDBSCAN) 

def test_topics():
    topic_model = TopicModel().BERTopic_model()
    assert isinstance(topic_model, BERTopic)



