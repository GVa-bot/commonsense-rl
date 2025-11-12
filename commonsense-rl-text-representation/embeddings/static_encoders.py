import torch
from torch import nn
from gensim import downloader as gensim_downloader
from sklearn.metrics import pairwise_distances
import numpy as np
import re


MAX_VOCAB_SIZE = 1000
id2word = ["<PAD>", "<UNK>"]
word2id = {w: i for i, w in enumerate(id2word)}


def emb_layer(keyed_vectors, trainable=False):
    """Create an Embedding layer from the supplied gensim keyed_vectors."""
    emb_weights = torch.Tensor(keyed_vectors.syn0)
    emb = nn.Embedding(*emb_weights.shape)
    emb.weight = nn.Parameter(emb_weights)
    emb.weight.requires_grad = trainable
    return emb


def load_glove():
    emb_model = gensim_downloader.load("glove-wiki-gigaword-300")
    return emb_model


def _get_word_id(word): # for Random Embedding only, modify this for a specific embeddings with the corresponding word2id
    if word not in word2id:
        if len(word2id) >= MAX_VOCAB_SIZE:
            return word2id["<UNK>"]

        id2word.append(word)
        word2id[word] = len(word2id)

    return word2id[word]


def _tokenize(text):
    # Simple tokenizer: strip out all non-alphabetic characters.
    text = re.sub("[^a-zA-Z0-9\- ]", " ", text)
    word_ids = list(map(_get_word_id, text.split()))
    return word_ids


def _process(texts):
    texts = list(map(_tokenize, texts))
    max_len = max(len(l) for l in texts)
    padded = np.ones((len(texts), max_len)) * word2id["<PAD>"]

    for i, text in enumerate(texts):
        padded[i, :len(text)] = text

    # padded_tensor = torch.from_numpy(padded).type(torch.long).to(device)
    padded_tensor = torch.from_numpy(padded).type(torch.long)
    # padded_tensor = padded_tensor.permute(1, 0)  # Batch x Seq => Seq x Batch
    return padded_tensor


def get_sentence_mean(word_vectors, token_ids, exclude_ids=[0, 1]):
    """
    Produce a fixed-length sentence vector given a matrix of word_vectors of shape
    (n x d), where n is the number of words and d is the word vector size.
    Arguments:
        word_vectos: (n x d array) Matrix of word vectors in the input sentence
        token_ids: (list) list of the token indices in the input sentence
        exclude_ids: (list) List of indices to exclude from the aggregation (such as UNK and PAD tokens)
    Returns:
        v (torch.Tensor): d-dimensional tensor containing the aggregated word vectors
    """
    exclude_ids = torch.Tensor(exclude_ids)
    mask = ~torch.isin(token_ids, exclude_ids)

    return word_vectors[mask].mean(dim=0)


if __name__ == "__main__":
    sentences = ["You see a table. There is an apple on the table.",
                 "You see an apple over a table in the corner of the room.",
                 "You make out something on the table. It looks like an apple.",
                 "You see a table with a hat on it.",
                 "You see a table with an orange on it."]
    sentences_token_idx = _process(sentences)

    print(sentences_token_idx)

    print("Loading GloVe model")
    vectors = load_glove()
    model = emb_layer(vectors)

    embeddings = model(sentences_token_idx)
    # sent_embeddings = embeddings.mean(dim=1)  # aggregate word vectors by averaging
    sent_embeddings = []
    for e, s in zip (embeddings, sentences_token_idx):
        sent_embeddings.append(get_sentence_mean(e, s))
    sent_embeddings = torch.Tensor(sent_embeddings)

    print("EMB shape", sent_embeddings.shape)

    for sent, emb in zip(sentences, sent_embeddings):
        print(sent, emb.shape)

    distances = pairwise_distances(sent_embeddings, metric="cosine")
    print("--\nSent 0 cosine distances to sents [0, 1, 2, 3]")
    print(*distances[0])


