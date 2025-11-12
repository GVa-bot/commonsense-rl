"""
Implements the classes to perform state generation based on language models, knowledge graphs and other input.
"""
import torch
from torch import nn
import numpy as np
import spacy
from multiprocessing import Pool
from embeddings.sentence_encoders import SentenceEncoder
from utils.generic import load_embeddings
from models import PretrainedEmbeddings, GAT, CQAttention
import re
from transformers import AutoTokenizer, AutoModel
import networkx as nx


def process_row(row):
    """
    Receives a `row` string and returns the tuple `w, v` where `w` is a word (str)
    and `v` is a numpy array.

    Args:
        row(str) : Input row (string).
    
    Returns:
        w(str) : The word.
        v(np.ndarray) : Word vector.
    """
    w, v_str = row.strip().split(" ", 1)
    v = np.array(v_str.split(" "), dtype=float)

    return w, v


def get_token_idx(tokens, word2idx):
    """
    This function takes a list of tokens and checks for its existence in `word2idx`.
    If a token `t` is not in `word2idx`, then it returns the index for the `unknown` token '[UNK]'
    
    Args:
        tokens(list(str)) : The tokens to be converted.
    """
    
    return [word2idx[t] if t in word2idx else word2idx['[UNK]'] for t in tokens]


class BaseStateGenerator(nn.Module):
    """
    The base class for the state generators.
    """
    def __init__(self):
        super().__init__()
        self.name = 'state_generator'

    def encode(self, observation):
        """
        Method for encoding the observation and inventory.
        """
        pass

    def get_parameters(self):
        """
        Return the models parameters.
        """
        return self.parameters()

    def forward(self, input, **kwargs):
        """
        Same as `self.encode`.
        """
        return self.encode(input)


class WordEmbeddingStateGenerator(BaseStateGenerator):
    """
    Performs state generation using a static word embedding model 
    and pooling.
    By default it reads in a text file in word2vec format where the first line contains
    `n` `d` with `n` denoting the number of words in the vocabulary and `d` indicating the embedding size.
    The remaining lines are of the form `<word> <v_1> <v_2> ... <v_d>` where `<v_i>` is the vector component `i`.
    """
    def __init__(self, input_path='./wordvectors/wiki-news-300d-1M.vec'):
        super().__init__()
        with open(input_path) as fin:
            n, d = fin.readline().strip().split(' ', 1)
            n, d = int(n), int(d)
            rows = fin.readlines()
            with Pool() as p:
                data = p.map(process_row, rows)
        words, vectors = zip(*data)
        words = np.array(words)
        vectors = np.array(vectors)

        # Set up default tokens
        words_def = ['[UNK]', '[PAD]', '[SEP]']
        vecs_def = np.zeros((len(words_def), d))  # These vectors are just for maintaining consistency of word_to_idx

        # Add default tokens to words and vectors
        words = np.concatenate((words_def, words))
        vectors = np.row_stack((vecs_def, vectors))

        self.idx_to_word = words
        self.vectors = vectors
        self.word_to_idx = {w: i for i, w in enumerate(self.idx_to_word)}

        self.nlp = spacy.load('en_core_web_sm')
            
        print("Finished processing")
    
    def tokenize(self, sentence, padding=True, max_sequence_length=None):
        """
        Tokenize sentence or batch of sentences.

        Args:
            sentence(str or iterable) : Sentences or batch of sentences.
            padding(bool) : If True, pads sequences to have the length of the longest sequence in the input to avoid having jagged arrays in the output.
            max_sequence_length(bool) : Truncates sequences that have more than this value of tokens. If `None`, does not truncated the input.

        Returns:
            tokens(list or list(list) or np.ndarray) : Tokenized sentence as list of tokens or as np.ndarray if `padding` is True.
        """

        if type(sentence) == str:
            docs = [self.nlp(sentence)]
        else:
            docs = self.nlp.pipe(sentence)   
        tokens = [[t.text for t in d] for d in docs]
        if padding:
            max_length = max(map(len, tokens))  # Get sequence of max length
            padded = np.full((len(tokens), max_length), '[PAD]', dtype=np.object_)
            for i, d in enumerate(tokens):
                for j, t in enumerate(d):
                    padded[i][j] = t
            tokens = padded
        if max_sequence_length is not None:  # truncate sequences
            tokens = tokens[:, :max_sequence_length]
        return tokens

    def convert_token_to_index(self, tokens):
        """
        Given input token(s), output the corresponding index of it.
        If a token is not in the models vocabulary, the index of '[UNK]' is returned instead.

        Args:
            tokens(str or list(str) or list(list(str))) : A single token, a list of tokens or a list of lists of tokens.
        
        Returns:
            idx(int or list(int) or list(list(int))) : The index of the input tokens.
        """
        if type(tokens) == str:
            return self.word_to_idx[tokens] if tokens in self.word_to_idx else self.word_to_idx['[UNK]']
        else:
            idx = np.zeros_like(tokens, dtype=int)
            if len(idx.shape) == 1:  # Single list of tokens
                for i, t in enumerate(tokens):
                    idx[i] = t
            else:
                for i, tks in enumerate(tokens):
                    idx[i] = [self.word_to_idx[t] 
                                if t in self.word_to_idx else self.word_to_idx['[UNK]'] 
                                for t in tks
                             ]

        return idx
                


    def encode(self, obs, max_sequence_length=512):
        """
        Encodes the input observation `obs` using the word embeddings.
        Applies tokenization to `obs`.

        Args:
            obs(str or iterable) : The observation description. Can be passed as a collection of observations for batch processing.
            max_sentence_length(int) : The maximum token length allowed of each `obs`. Tokens beyond that will be truncated.

        Returns:
            obs_emb(torch.Tensor) : The encoding of `obs` of shape `n` x `dim` where `n` is the batch size.

        """

        tokens = self.tokenize(obs, padding=True, max_sequence_length=max_sequence_length)
        idx = self.convert_token_to_index(tokens)

        # Performing (mean) pooling of word vectors in each sentence
        embeddings = np.mean(self.vectors[idx], axis=1)

        return embeddings


class CALMStateGenerator(BaseStateGenerator):
    """
    State generator for the CALM architecture.
    Combines DRRN encoder + GPT2 for action scoring.
    """

    def __init__(self, device=None, **kwargs):
        super().__init__()
        pass


class SBERTStateGenerator(BaseStateGenerator):
    """
    State generator that uses a SentenceBERT (SBERT) model.
    Attributes:
        device(str) : The CUDA device id.
        output_attentions(bool) : If True, the underlying lm will output attention weights.
    """
    def __init__(self, device=None, output_attentions=True, **kwargs):

        super().__init__()
        self.encoder = SentenceEncoder(device=device, output_attentions=output_attentions, **kwargs)

    def encode(self, obs, **kwargs):
        """
        Encodes the input observations.

        Encodes the input observation `obs` using the word embeddings.
        Applies tokenization to `obs`.

        Args:
            obs(str or iterable) : The observation description. Can be passed as a collection of observations for batch processing.
            max_sentence_length(int) : The maximum token length allowed of each `obs`. Tokens beyond that will be truncated.

        Returns:
            obs_emb(torch.Tensor) : The encoding of `obs` of shape `n` x `dim` where `n` is the batch size.

        """

        obs_emb = self.encoder(obs, **kwargs)

        return obs_emb['embeddings']
    
    def get_attention_weights(self, obs, **kwargs):
        """
        Tokenizes observation and returns tokens and attention weights.

        Args:
            obs(str or iterable) : The observation text.
            max_sentence_length(int) : The maximum number of tokens allowed in `obs`.

        Returns:
            tokens(list) : The list of tokens.
            attention_weights(torch.Tensor) : The attention weights of each token.
        """

        output = self.encoder(obs, return_tokens=True, return_attention_weights=True, **kwargs)

        return output['tokens'], output['attention_weights']

    
    def get_parameters(self):
        """
        Returns SBERT parameters.

        Returns:
            parameters(iterable) : The iterable of Torch parameters.
        """
        return self.encoder.model.parameters()

    def forward(self, input, **kwargs):
        return self.encode(input, **kwargs)


class HashcodeStateGenerator(BaseStateGenerator):
    """
    Hashcode state generator based on the Blindfolded Textgame agent.
    """

    def __init__(self, hidden_size=128, device=None, seed=0, **kwargs):
        super().__init__()
        self.hidden_size = hidden_size
        self.device = device
        self.seed = seed
        self.name = 'hash'
        self.hash_cache = dict()
    
    def encode(self, input, **kwargs):
        """
        Encode the string `s` using hash and random gaussian vectors.
        For each string in `input`, apply the builtin Python function `hash()`.
        The resulting integer is then used as seed to a torch.normal_ vector.
        Results are cached so that if an integer has been seen before, its vector is
        retrieved form a table.

        Args:
            input(iterable(str)) : Batch encode list of strings.
        
        Returns:
            output(torch.Tensor) : An `n x dim` tensor with of the input encodings.
        """

        # Batchify single input, if needed.
        if type(input) == str:
            input = [input]

        hashcodes = [hash(s) for s in input]
        output = torch.zeros((len(input), self.hidden_size)).to(self.device)
        for i, code in enumerate(hashcodes):
            if code in self.hash_cache:
                output[i] = self.hash_cache[code]
            else:
                output[i] = torch.zeros(self.hidden_size) \
                                    .normal_(generator=torch.random.manual_seed(code)) \
                                    .to(self.device)
                self.hash_cache[code] = output[i]
        return output
    
    def forward(self, input, **kwargs):
        """
        Alias to self.encode.

        Args:
            input(iterable(str)) : Iterable of strings to be encoded.
        
        Returns:
            output(torch.Tensor) : `n x dim` tensor of encoded inputs.
        """
        return self.encode(input, **kwargs)

class GraphStateGenerator(BaseStateGenerator):
    """
    State generator that uses a Graph Neural Network to encode observations.
    """

    def __init__(self, device, hidden_size=64, dropout_ratio=0.0, attention_type='simple', 
                 n_heads=1, output_attentions=False, graph_type='amr', use_text_encoder=False,
                 **kwargs):
        super().__init__()

        model_name='sentence-transformers/all-MiniLM-L12-v2'

        self.device = device
        self.dropout_ratio = dropout_ratio
        self.attention_type = attention_type
        self.hidden_size = hidden_size
        self.use_text_encoder = use_text_encoder
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name, output_attentions=output_attentions)
        self.model.to(device)
        self.model.eval()

        if self.use_text_encoder:
            self.text_encoder = SentenceEncoder(device=device, 
                                        model_name=model_name, 
                                        **kwargs)
        else:
            self.text_encoder = None

        self.vocab = self.tokenizer.get_vocab()
        self.local_graph = nx.Graph()

        # Keep track only of the known entities as seen on the original kg code.
        # We will increase the entity vocab as we progress, use word embeddings to take care of new entities.
        self.entities = list()  # List of known/seen entities to get embeddings for.
        self.entities2id = dict()

        words = [t for t in self.vocab if 'Ġ' not in t]
        self.vocab = {t: i for i,t in enumerate(words)}
        print(">>> vocab size", len(self.vocab))

        self.graph_embeddings = None

        self.dim = self.get_embeddings("Sample observation test")[0].shape[-1]
        self.hidden_size = hidden_size

        # Note: When using transformer-based models for word embeddings, we can compute the contextual embedding
        # on the word

        # Instantiate graph embeddings
        # self.graph_embeddings = torch.rand((len(self.vocab), self.dim)).to(self.device)

        self.graph_projection = torch.nn.Linear(self.dim, hidden_size, bias=False).to(self.device)

        # Initialize contextless embeddings
        # These will be updated once the agent starts playing games
        # for t in self.vocab:
        #     tokens = self.tokenizer(t, return_tensors='pt')
        #     model_output = self.model(tokens['input_ids'])
        #     v = torch.mean(model_output[0][0][1:-1], dim=0)
        #     # print(t, model_output[0][0].shape)
        #     # print(v.shape)
        #     self.graph_embeddings[self.vocab[t]] = v

        self.gat = GAT(hidden_size, hidden_size, dropout_ratio, attention_type=attention_type,
                                   alpha=0.2, nheads=n_heads).to(self.device)

        self.lattention = CQAttention(block_hidden_dim=hidden_size,
                                          dropout=self.dropout_ratio, attention_type=self.attention_type).to(self.device)
        self.lattention_prj = torch.nn.Linear(hidden_size * 4, hidden_size, bias=False).to(self.device)

        if graph_type == 'amr':
            from transition_amr_parser.parse import AMRParser
            self.amr_cache = dict()
            self.checkpoint = "DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt"
            self.graph_parser = AMRParser.from_checkpoint(self.checkpoint)


    def forward(self, input, **kwargs):
        """
        Encode `input` using the Graph Neural Network.
        The batch of strings `input` is tokenized and encoded by a LM to get the embeddings.
        Then, a graph of the `input` is constructed using AMR.
        The resulting graph and embeddings are fed to a Graph Attention Network (GAT).
        The output is a dense vector representation.

        During this process, `self.graph_embeddings` are updated with the contextual embeddings found in training.

        Args:
            input(list[str]) : The batch input observations to encode.
        
        Returns:
            x (torch.Tensor) : The dense vector representation of the state.
        """

        # Cleanup input (removing symbol and noisy text)
        if type(input) == str:
            input = [input]
        clean_input = [re.split('Welcome to TextWorld!', t)[-1] for t in input]

        input = clean_input

        # Obtain embeddings and tokens from `input`
        emb, tks = self.get_embeddings(input)

        # Obtain AMR string
        amr_strings = list()
        for i, t in zip(input, tks['tokens']):
            if i in self.amr_cache:
                amr_strings.append(self.amr_cache[i])
            else:
                a = self.graph_parser.parse_sentences([t])[0][0]
                amr_strings.append(a)
                self.amr_cache[i] = a

        # Get graphs and adjacency matrices
        # graphs, adjs = zip(*[self.make_graph(s) for s in amr_string[0]])
        adjs = torch.cat([self.make_graph(s) for s in amr_strings]).unsqueeze(0)
        emb = self.graph_projection(self.graph_embeddings).unsqueeze(0)
        
        x = self.gat(emb, adjs)

        mask = torch.ones((len(input),1), device=self.device, requires_grad=False).byte().to(self.device)
        state_hidden = torch.mean(emb, dim=1).unsqueeze(0)
        obs_encoding = self.lattention(state_hidden, x, mask, adjs.sum(dim=2) > 0)
        obs_encoding = self.lattention_prj(obs_encoding)

        x = obs_encoding.squeeze(1)

        if self.text_encoder:
            x_text = self.text_encoder(input)['embeddings']
            x = torch.column_stack((x, x_text))  # Concatenate both representations
            
        return x


    def make_graph(self, amr_string):
        """
        Given an AMR output string, creates a NetworkX graph.

        Args:
            amr_string(str) : The input AMR string.
        
        Returns:
            g(networkx.DiGraph) : The directed graph extracted from the input.
        """

        g = nx.Graph()
        adj_matrix = torch.zeros((len(self.entities), len(self.entities))).to(self.device)
        rows = amr_string.split("\n")
        for row in rows:
            if re.search('::node', row):  # Make a node
                try:
                    prefix, node_id, label, range = row.split('\t', 3)
                    g.add_node(label, token_id=self.vocab[label] if label in self.vocab else '<unk>')
                except ValueError as e:
                    print("Value error", e, row)
            
            if re.search('::edge', row):  # Make an edge
                prefix, node_src, edge_label, node_tgt, id_src, id_tgt = row.split('\t', 5)
                g.add_edge(node_src, node_tgt, relation=edge_label)

        self.local_graph = nx.compose(self.local_graph, g)

        for u, v, a in self.local_graph.edges(data=True):
            if u in self.entities2id and v in self.entities2id:
                adj_matrix[self.entities2id[u]][self.entities2id[v]] = 1.0
                adj_matrix[self.entities2id[v]][self.entities2id[u]] = 1.0

        return adj_matrix

    def get_embeddings(self, sentences, update_contextual_embeddings=True):
        """
        Tokenize and encode `sentence`, returning word embeddings for each word in the input.
        Note that `self.graph_embeddings` get updated in this call with the current contextual embedding.

        Args:
            sentences(list[str]) : The batch of sentences to encode.
        
        Returns:
            embeddings(torch.Tensor(b, n, dim)) : The tensors for each word in `sentence`. Shape is batch x max-sentence-length x dimension.
            encoded_tokens(dict) : The tokenized input. Keys are 'input_ids' with the token ids and 'attention_mask' with the attention masks.
        """

        if type(sentences) == str:
            sentences = [sentences]
        
        encoded_input = self.tokenizer(sentences, padding=True, 
                                        truncation=True, return_tensors='pt').to(self.device)

        with torch.no_grad():
                model_output = self.model(**encoded_input)


        encoded_input['tokens'] = list()
        for t, att in zip(encoded_input['input_ids'], encoded_input['attention_mask']):
            # Maybe strip Ġ from `tk`.
            tokens = [tk.strip('Ġ').lower() for tk, a in zip(self.tokenizer.convert_ids_to_tokens(t), att) if a == 1 and tk != '<s>' and tk != '</s>']  # Skip <s> tokens
            encoded_input['tokens'].append(tokens)
        
        if update_contextual_embeddings:  # Time to update embeddings
            for embs, tokens in zip(model_output[0], encoded_input['tokens']):
                for x, tkn in zip(embs[1:1+len(tokens)], tokens):  # Skip the first and last tokens as they are <s> and </s>, respectively
                    if tkn in self.vocab:  # Update `tkn` embeddings
                        # print(tkn, self.vocab[tkn])
                        # self.graph_embeddings[self.vocab[tkn]] = x
                        if not tkn in self.entities2id:
                            self.entities2id[tkn] = len(self.entities2id)
                            self.entities.append(tkn)
                            if self.graph_embeddings is None:
                                self.graph_embeddings = x
                            else:
                                self.graph_embeddings = torch.vstack((self.graph_embeddings, x))

        # model_output[0] holds the token embeddings
        # It has shape (b, n, dim) where b is the batch size, n is the max sentence length (including [CLS] and [SEP] tokens)
        # dim is the embedding dimension.

        return model_output[0], encoded_input

        

class AMRStateGenerator(BaseStateGenerator):
    """
    Implements the state generator using AMR.
    """
    def __init__(self, device, amr_only=True, **kwargs):
        super().__init__()
        from transition_amr_parser.parse import AMRParser

        self.checkpoint = "DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt"
        self.encoder = SentenceEncoder(device=device, 
                                        model_name='sentence-transformers/all-MiniLM-L12-v2', 
                                        **kwargs)
        self.device = device
        self.amr_only = amr_only  # If True, output is *only* AMR, not concatenated with LM vectors.
        self.parser = AMRParser.from_checkpoint(self.checkpoint)
        self.name = 'amr' if self.amr_only else 'amr-lm'
        self.nlp = spacy.load('en_core_web_sm')

        self.amr_cache = dict()  # Store pre-parsed sentences

        # Get size of encoder vector.
        hidden_size = self.encoder(['Sample Sentence'])['embeddings'].shape[1]
        self.hidden_size = hidden_size
    
    def get_parameters(self):
        return self.parameters()
    
    def tokenize(self, texts, sentencize=True):
        """
        Tokenize a batch of texts.

        Args:
            texts(list) : List of strings to be tokenized/sentencized.
            padding(bool) : Input is padded up to `max_sequence_length`.
            max_sequence_length(int) : Truncate sequences longer than this value.
            sentencize(bool) : If True, output are lists of tokenized sentences. 
                                If false, input is tokenized and returned as a single list.

        Returns:
            encoded_texts(list) : List of tokenized texts.
        """

        docs = self.nlp.pipe(texts)

        encoded_texts = list()

        if sentencize:
            for doc in docs:
                doc_sents = list()
                for sent in doc.sents:
                    s = [t.text for t in sent if t.is_alpha]
                    if len(s) > 0:
                        doc_sents.append(s)
                encoded_texts.append(doc_sents)
        else:
            for doc in docs:
                tks = [[t.text for t in doc if t.is_alpha]]
                encoded_texts.append(tks)
        
        return encoded_texts

    def forward(self, input, **kwargs):
        """
        Encode the input text(s) using the AMR parser.

        Args:
            input(str, list) : Batch of strings to be processed.
        
        Returns:
            encoding(torch.Tensor) : The AMR-based encoding of the input state.
        """
        if type(input) == str:
            input = [input]  # Batchify single string input
        encoded_input = self.tokenize(input, sentencize=False)

        # Note: AMR is able to parse non-sentencized inputs and detect sentence breaks.
        # Output is a nested multi-sentence encoding where sentences have unique identifiers such as snt1, snt2, etc.
        encoded_output = list()
        with torch.no_grad():
            for i, e in zip(input, encoded_input):
                if i in self.amr_cache:
                    encoded_output.append(self.amr_cache[i])
                else:
                    # Compute new representation
                    parsed_e = self.parser.parse_sentences(e)
                    encoded_output.append(parsed_e)

                    self.amr_cache[i] = parsed_e

        amr_strings = list()
        for batch_encoding in encoded_output:
            for _, enc in enumerate(batch_encoding[0]):
                amr_clean = re.split("\n", enc)
                amr_clean = [t for t in amr_clean if re.search("\#", t) is None]
                amr_strings.append('\n'.join(amr_clean))  # Skip the lines starting with '#'
        
        amr_embeddings = self.encoder(amr_strings)['embeddings']

        # If only AMR is wanted, we are done here.
        if self.amr_only:
            return amr_embeddings
        
        # Otherwise, move on to LM embeddings.
        lm_embeddings = self.encoder(input)['embeddings']

        embeddings = torch.column_stack((amr_embeddings, lm_embeddings))
        return embeddings
        
class SimpleStateGenerator(BaseStateGenerator):
    """
    This class implements the state generator using the Simple Agent strategy with GloVe embeddings.
    """

    def __init__(self, device, hidden_size=128, **kwargs):
        super().__init__()
        emb_model = load_embeddings('', emb_type='glove')
        self.encoder = PretrainedEmbeddings(emb_model, False).to(device)
        self.vocab = emb_model.vocab
        self.device = device
        self.hidden_size = hidden_size
        self.name = 'simple'
        input_size = self.encoder.dim

        self.encoder_gru = nn.GRU(input_size, hidden_size, batch_first=True).to(self.device)
        self.nlp = spacy.load('en_core_web_sm')

    def get_parameters(self):
        return self.parameters()

    def tokenize(self, texts, padding=True, max_sequence_length=768):
        """
        Tokenize batch of texts.

        Args:
            texts(list) : Batch of texts to tokenize.
        
        Returns:
            tokens(list(list)) : Tokenized texts.
        """
        # Get tokenized text
        docs = self.nlp.pipe(texts)
        tokens = list()
        max_sentence = 0
        for doc in docs:
            tokens.append([t.text.lower() for t in doc])
            if len(tokens[-1]) > max_sentence:
                max_sentence = len(tokens[-1])
        if padding:
            # Add padding tokens to get outputs of the same length
            for i, s in enumerate(tokens):
                pad_size = max_sentence - len(s)
                tokens[i] = tokens[i] + ['<PAD>'] * pad_size
        
        token_ids = list()
        for i, s in enumerate(tokens):
            tokens[i] = tokens[i][:max_sequence_length]
            token_ids.append([self.vocab[t].index if t in self.vocab else self.vocab['<UNK>'].index for t in tokens[i]])

        return tokens, token_ids

    def forward(self, input, **kwargs):
        """
        Encode input using the GRU. 
        Input must be a string, which will be tokenized and passed through the encoder gru for the final encoding.

        Args:
            input(str) : The text to be encoded (can be batched).

        Returns:
            state_embs(torch.Tensor) : The encoded input as a vector of shape (batch, hidden_size).
        """
        
        # Batchify input, if needed
        if type(input) == str:
            input = [input]
        
        tokens, token_ids = self.tokenize(input)
        token_ids = torch.Tensor(token_ids).long().to(self.device)
        embs = self.encoder(token_ids)
        
        # Embs contain the sequences of word embeddings from the input.
        # Now we pass it through the GRU.
        state_outs, state_embs = self.encoder_gru(embs)
        # Combine all GRU layers by averaging.
        # In practice, if the number of layers is 1, this only removes the first dimension of the tensor.
        state_embs = torch.mean(state_embs, dim=0)  
        return state_embs


def main():
    obs = ["-= Bedroom =-\nI am sorry to announce that you are now in the bedroom. You begin to take stock of what's here.\n\nYou can make out a wardrobe. Wow, isn't TextWorld just the best? The wardrobe is empty, what a horrible day! You can make out an opened chest of drawers right there by you. The chest of drawers contains a clean red dress. You make out a bed. But oh no! there's nothing on this piece of junk. As if things weren't amazing enough already, you can even see a dark carpet. The dark carpet is normal. But the thing is empty, unfortunately. Aw, here you were, all excited for there to be things on it! You make out a nightstand. Unfortunately, there isn't a thing on it. You can make out a dressing table. The dressing table is ordinary. But the thing hasn't got anything on it. Hey, want to see a desk chair? Look over there, a desk chair. The desk chair appears to be empty. You make out a desk. The desk is ordinary. The desk appears to be empty.",
            "You are in the Kitchen. You see an apple. You see a table but there isn't a thing on it. You make out a door."]
    st_encoder = WordEmbeddingStateGenerator()
    sbert_encoder = SBERTStateGenerator()

    embeddings = st_encoder.encode(obs)
    print("Embeddings shape (WordEmb)", embeddings.shape)
    embeddings_sbert = sbert_encoder.encode(obs)
    print("Embeddings shape (SBERT)", embeddings_sbert.shape)



if __name__ == "__main__":
    main()

