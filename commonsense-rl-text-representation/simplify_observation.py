import torch
import numpy as np


def pos_simplify(obs, nlp, keep_pos={'NOUN', 'PROPN', 'ADJ'}):
    """
    Simplify observation based on part-of-speech.
    Words are returned in the same order as they originally appear.

    Args:
        obs(str) : The input observation.
        nlp(spacy.model) : The spacy model to tokenize and retrieve POS-tags.
        keep_pos(set[str]) : The set of POS tags to keep.
    
    Returns:
        obs_simp(str) : The simplified observation.
    """

    splits = obs.split("\n", 1)

    if len(splits) > 1:
        obs_loc = splits[0]  # The location name on top (such as in Zork)
        obs = splits[1:]
    doc = nlp(obs)
    tokens_simp = [t.text for t in doc if t.pos_ in keep_pos]
    obs_simp = " ".join(tokens_simp)
    obs_simp = obs_loc + "\n" + obs_simp
    return obs_simp


def shuffle_obs(obs, nlp):
    """
    Shuffle the tokens in `obs`.

    Args:
        obs(str) : The observation string.
        nlp(spacy.model) : The Spacy model to tokenize.
    
    Returns:
        shuffled_obs(str) : The observation with shuffled tokens.
    """

    doc = nlp(obs)
    tokens = [t.text for t in doc]
    np.random.shuffle(tokens)  # in-place shuffling

    return " ".join(tokens)


def attention_simplify(obs, state_generator, top_k=5):
    """
    Simplify observation by keeping the words with the most attention weights.
    The attention is filter and words are returned in the same order as they originally appear.

    Args:
        obs(str) : The input observation.
        encoder(SBERTStateGenerator) : The StateGenerator object containing method `get_attention_weights`.
        top_k(int) : The number of words to output.
    
    Returns:
        obs_simp(str) : The simplified observation.
    """

    tokens, attentions = state_generator.get_attention_weights(obs)
    attentions = attentions.flatten()
    idx_sort = torch.argsort(attentions)

    tokens_simp = [tokens[i] for i in idx_sort[-top_k:]]

    return " ".join(tokens_simp)


def get_tokens_and_attentions(obs, state_generator):
    """
    Returns the tokens and the attention weights for a given observation.
    By default, the attention weights are obtained by averaging the attention heads of the [CLS] token
    in the last layer.

    Args:
        obs(str) : The observation string.
        state_generator(SBERTStateGenerator) : The StateGenerator object.

    Returns:
        tokens(list[str]) : The tokenized observation.
        att(torch.Tensor) : The attention weights for each token
    """

    tokens, attentions = state_generator.get_attention_weights(obs)
    attentions = attentions.flatten().cpu().numpy()

    return tokens, attentions