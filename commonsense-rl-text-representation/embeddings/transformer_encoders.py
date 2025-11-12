from sentence_transformers import SentenceTransformer
from sklearn.metrics import pairwise_distances


def get_model(model_name="sentence-transformers/all-MiniLM-L6-v2"):
    """
    Returns a SentenceTransformer model from HuggingFace's API.
    The default model_name is `all-Mini-LM-L6-v2`.
    Arguments:
        model_name: (string) The name of the model to get from HuggingFace. For a full list, see: `https://www.sbert.net/docs/pretrained_models.html`.
    Returns:
        model: (SentenceTransformer) The HuggingFace transformer
    """

    model = SentenceTransformer(model_name)
    return model


if __name__ == "__main__":
    sentences = ["You see a table. There is an apple on the table.",
                 "You see an apple over a table in the corner of the room.",
                 "You make out something on the table. It looks like an apple.",
                 "You see a table with a hat on it.",
                 "You see a table with an orange on it.",
                 "You see a table with an apple on it."]
    model = get_model()

    print(dir(model))
    modules = [m for m in model.modules()]
    print(modules)
    print(modules[0].output_attentions, " output_attentions?")
    embeddings = model.encode(sentences)

    for sent, emb in zip(sentences, embeddings):
        print(sent, emb.shape)
    
    distances = pairwise_distances(embeddings, metric="cosine")

    print("--\nSent 0 cosine distances to sents [0, 1, 2, 3]")
    print(*distances[0])
