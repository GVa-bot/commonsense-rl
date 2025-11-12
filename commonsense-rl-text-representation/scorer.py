import torch
import torch.nn as nn
import torch.nn.functional as F
from models import PretrainedEmbeddings, GAT, GraphCoAttention, CQAttention, SelfAttention, Attention, StackedGraphConvolution
from utils.generic import masked_softmax
from transformers import AutoTokenizer, AutoConfig, AutoModelForMultipleChoice, AutoModelForNextSentencePrediction


class OracleCommandScorer(nn.Module):
    def __init__(self):
        super(OracleCommandScorer, self).__init__()

    def forward(self, obs, obs_mask, commands, commands_mask):
        pass

    def reset_hidden(self,batch_size):
        pass


class LinearScorer(nn.Module):
    """
    Implements a linear scorer for observation and command inputs.
    It uses the interaction function as describe by Zelinka, 2017 (http://www.ms.mff.cuni.cz/~zelinkm/text-games/thesis.pdf)
    to produce Q-values.
    """

    def __init__(self, hidden_size, device):
        super().__init__()
        self.device = device
        self.hidden_size = hidden_size

        # Define the interaction function as
        self.reset_hidden()
        self.f_loss = nn.MSELoss()
        # self.optimizer = torch.optim.SGD(self.model.parameters(), lr=0.01, momentum=0.09)
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=0.01)

    def reset_hidden(self, batch_size=0):
        self.model = nn.Sequential( 
                                nn.Linear(self.hidden_size, self.hidden_size),
                                nn.ReLU(),
                                nn.Linear(self.hidden_size, 1),
                                nn.Sigmoid()
                                ).to(self.device)

    def forward(self, obs_emb, cmds_emb, mask=None):
        """
        Forward propagation on observation and command embeddings.
        The input to the scorer model is composed of the concatenation of `obs_emb`
        and each command embedding from `cmds_emb`.
        Command lists of different sizes must be padded and passed via `mask`.
        Args:
            obs_emb(torch.Tensor) : A `b` x `dim` tensor where `b` is the batch size.
            cmds_emb(torch.Tensor) : A `b` x `n_cmds` x `dim` tensor where `b` is the batch size and `n_cmds` is the number of available commands.
            mask(torch.Tensor) : A `b` x `n_cmds` tensor of booleans to discard padded commands.

        Returns:
            scores(torch.Tensor) : The scores of each command applied to the input observation.
            probs(torch.Tensor) : The softmax probabilities of each score.
            index(torch.Tensor) : The index of the best action to take.
            q_value(torch.Tensor) : The q_value of the action.
        """ 
        batch_size = obs_emb.size(0)
        input_tensors = list()

        for b in range(batch_size):
            # Concatenate obs_emb with each cmds_emb
            input_tensors.append(torch.stack([torch.cat((obs_emb[b], cmds_emb[b][i])) 
                                            for i in range(cmds_emb[b].size(0)) 
                                            if mask is None or mask[b][i]
                                 ])
                                )
        input_tensors = torch.stack(input_tensors)

        scores = self.model(input_tensors)
        scores = scores.squeeze(-1)  # Squeeze out the last dimension added by model

        probs = F.softmax(scores, dim=1)
        index = probs.multinomial(num_samples=1)
        value = scores

        return scores, probs, index, value
 

class GRUScorer(nn.Module):
    """
    The `GRUScorer` is designed to be used with the LanguageAgent.
    It is purely a scorer, it is not meant to extract the representation from the input.
    Rather, the input to the `GRUScorer` must be embeddings of a LA Agent.
    Thus, it does not use any language model itself.
    """

    def __init__(self, hidden_size, device, bidirectional=False):
        super().__init__()
        self.device = device
        self.state_hidden = None
        self.bidirectional = bidirectional
        self.hidden_size = hidden_size

        # Encoders for the observations and commands
        self.obs_encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True,
                                    bidirectional=self.bidirectional).to(device)
        self.cmd_encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True,
                                        bidirectional=self.bidirectional).to(device)
        # Encoder for the state representation
        self.state_gru = nn.GRU(hidden_size, hidden_size, batch_first=True).to(device)

        self.bi_factor = (2 if self.bidirectional else 1) # hidden size multiplier when bidirectional is used
        self.critic = nn.Linear(hidden_size*self.bi_factor, 1).to(device)

        self.att_cmd = nn.Sequential(nn.Linear(hidden_size * self.bi_factor, 
                                               hidden_size * self.bi_factor),
                                     nn.ReLU(),
                                     nn.Linear(hidden_size * self.bi_factor, 1)
                                    ).to(device)
        self.f_loss = nn.MSELoss()

        self.optimizer = torch.optim.Adam(self.parameters(), 0.00025)

    def reset_hidden(self, batch_size=1):
        self.state_hidden = None
    
    def forward(self, obs_emb, cmds_emb, **kwargs):
        """
        Performs forward prop.
        Input shape is `batch` x `n` x `d` for both `obs_emb` and `cmds_emb`.
        Where `n` is the sequence length. I.e., either no. of observation embeddings 
         or no. of commands.
        """
        batch_size = obs_emb.size(0)
        nb_cmds = cmds_emb.size(1)
        obs_emb = obs_emb.unsqueeze(1)  # add sequence_length dimension

        # This outputs `seq` x `batch` x `hidden_size`
        encoder_output, obs_encoding = self.obs_encoder_gru(obs_emb)
        # Note that `obs_encoding` the last hidden layer of the GRU
        # with shape `b * num_layers` x `batch` x `hidden_size` (where b is the bidirectional factor)
        # We permute it to be `batch` * `b * num_layers` x `hidden_size`
        # obs_encoding = obs_encoding.permute(1, 0, 2)

        if self.state_hidden is None:
            # State hidden needs to have shape `seq_length` x `batch` x `hidden_size`
            # More info, see `input` and `output` at https://pytorch.org/docs/stable/generated/torch.nn.GRU.html
            # Note: this must be done before permuting `obs_encoding`.
            self.state_hidden = torch.zeros_like(obs_encoding) # .permute(1, 0, 2)
        
        obs_encoding = obs_encoding.permute(1, 0, 2)  # switch to batch x seq length x dim

        state_output, state_hidden = self.state_gru(obs_encoding, self.state_hidden)
        with torch.no_grad():
            self.state_hidden = state_hidden.detach()
      
        value = self.critic(state_output)
        state_hidden = state_hidden.transpose(0, 1).contiguous().squeeze(1)  # batch x hidden

        # We do not need to apply the GRU to the command embedding since they are
        # not sequences, just embedded commands
        cmds_encoding = cmds_emb  

        if torch.any(torch.isnan(obs_encoding)):
            print("**error**")

        # Unsqueeze state_hidden for batching
        state_hidden = state_hidden.unsqueeze(1)
        # Batch matmul `command` x `state`
        scores = torch.bmm(cmds_encoding, state_hidden.transpose(2,1))
        scores = scores.squeeze(-1)  # Squeeze the last dimension added by bmm

        probs = F.softmax(scores, dim=1)
        # Get mask for PAD commands
        mask = torch.stack([torch.all(cmds_emb[b][:, ] == 0, dim=1) for b in range(batch_size)])
        probs = F.softmax(probs, dim=1)
        p = probs.clone()  # need to clone to zero-out pad commands  
        p[mask] = 0 # zero-out pad commands

        scores = probs

        # Draw a sample action command from the distribution of score-probs
        index = p.multinomial(num_samples=1)  # batch x idx
        # Alternatively, we can choose the argmax prob
        # index = probs.argmax(dim=1)

        return scores, probs, index, value


class CommandScorerWithLMEncoder(nn.Module):
    def __init__(self, encoder, device, hidden_size=128, train_lm=False, lr=1e-4):
        """
        Init. command scorer.

        Args:
            device(str) : Cuda device
            encoder(callable) : Language encoder (required). Must extend `nn.Module` for gradient computation.
            tokenizer(callable) : Tokenizer to use in the input text. Default=None will use the default tokenizer.
            hidden_size(int) : The size of the GRU's hidden layer.
            train_lm(bool) : If True, the optimizer will receive the encoder parameters for fine-tuning.        
        """
        super().__init__()
        self.device = device
        
        # Get encoder shape
        self.encoder_dim = encoder("Sample Sentence").shape[1]
        self.encoder = encoder
        self.state_action_gru = nn.GRU(2*self.encoder_dim, hidden_size, batch_first=True).to(device)
        self.output_layer = nn.Linear(hidden_size, 1).to(device)

        self.f_loss = torch.nn.MSELoss()

        # Combine the encoder + scorer parameters
        if train_lm:
            optim_params = list(self.encoder.get_parameters()) + list(self.parameters())
        else:
            optim_params = self.parameters()

        self.optimizer = torch.optim.Adam(optim_params, lr=lr)
    
    def reset_hidden(self, batch_size=None):
        self.state_hidden = None
    
    def forward(self, state: str, cmd: str, input_is_sequence=False, no_grad=True):
        """
        Performs forward propagation on the input embeddings for state and command.
        The input strings are encoded using the scorer`s `encoder`, producing embeddings.
        The concatenation the state and command embeddings is fed to the GRU, which returns the output.
        The output is the q-value of the state-action pair.

        Args:
            state(str) : The state description.
            cmd(str) : The command to evaluate.
            input_is_sequence(bool) : Indicates whether the input is a sequence. If True, no extra dimension will be added to account for batches of sequences.
            no_grad(bool) : If False, the language model will expose gradients (for training/fine-tuning).

        Returns:
            q_value(float) : The Q-value for the state-action pair.
        """

        state_emb = self.encoder(state, no_grad=no_grad)
        cmd_emb = self.encoder(cmd, no_grad=no_grad)
        x = torch.column_stack((state_emb, cmd_emb))
        if not input_is_sequence:
            x = x.unsqueeze(1)  # Add `L` or sequence length dimension so that GRU returns batch

        state_output, state_hidden = self.state_action_gru(x, self.state_hidden)
        q_value = self.output_layer(state_hidden).flatten()

        return q_value, state_hidden

class CommandScorerWithLMOnly(nn.Module):
    """
    A command scorer that utilizes the output of a language model to score the next action.
    """
    def __init__(self, encoder, device, metric="cosine"):
        super().__init__()
        self.encoder = encoder
        self.device = device
        
        if metric == 'cosine':
            self.predictor = nn.CosineSimilarity()
        else:
            self.predictor = metric
    
        self.state_hidden = None  # For compatibility purposes

    def reset_hidden(self, batch_size=0):
        pass

    def forward(self, state: str, cmd: str, **kwargs):
        """
        Performs forward prop on the input states and commands.
        Applies `self.predictor` to the encoded `state` and `cmd` to get q-value.

        Args:
            state(str) : The state description.
            cmd(str) : The command to evaluate.
            **kwargs(dict) : Keyword arguments to pass on to encoder.

        Returns:
            q_value(float) : The Q-value for the state-action pair.
            hidden_state(None) : The hidden_state (for compatibility purposes).
        """

        state_emb = self.encoder(state)
        cmd_emb = self.encoder(cmd)

        q_value = self.predictor(state_emb, cmd_emb)

        return q_value, None

class CommandScorerWithMultipleChoice(nn.Module):
    """
    A command scorer that utilizes a multiple choice answerer model to predict the next action.
    """
    def __init__(self, device, model_name='roberta'):
        super().__init__()

        self.device = device
        
        if model_name == 'roberta':
            config = AutoConfig.from_pretrained('distilroberta-base')
        elif model_name == 'albert':
            config = AutoConfig.from_pretrained('albert-base-v2')
        elif model_name == 'xlnet':
            config = AutoConfig.from_pretrained('xlnet-base-cased')
        elif model_name == 'mpnet':
            config = AutoConfig.from_pretrained('microsoft/mpnet-base')
        elif model_name == 'bert':
            config = AutoConfig.from_pretrained('bert-base-cased')
        else:
            raise NotImplementedError("Model not implemented", model_name)

        self.tokenizer = AutoTokenizer.from_pretrained(config._name_or_path)
        self.model = AutoModelForMultipleChoice.from_config(config).to(device)

        self.f_loss = torch.nn.MSELoss()
        optim_params = self.parameters()
        self.optimizer = torch.optim.Adam(optim_params, lr=1e-4)

    def reset_hidden(self, batch_size=0):
        pass

    def forward(self, state: str, cmd: str, no_grad: bool=True, **kwargs):
        """
        Perform forward pass of the multiple choice for the input `state` and command `cmd`.

        Args:
            state(str) : The state string.
            cmd(str) : The command to be evaluated with state.
        
        Returns:
            q_value(float) : The q-value associated with `state` and `cmd`.
            hidden_state(None) : For compatibility (unused).
        """
        # with torch.no_grad():
        if no_grad:
            with torch.no_grad():
                encoding = self.tokenizer(state, cmd, return_tensors='pt', padding=True, truncation=True).to(self.device)
                outputs = self.model(**{k: v.unsqueeze(0) for k, v in encoding.items()})
                q_value = outputs.logits.squeeze(0)
        else:
                encoding = self.tokenizer(state, cmd, return_tensors='pt', padding=True, truncation=True).to(self.device)
                outputs = self.model(**{k: v.unsqueeze(0) for k, v in encoding.items()})
                q_value = outputs.logits.squeeze(0)
        return q_value, None

class CommandScorerWithNextSentencePrediction(nn.Module):
    def __init__(self, device, model_name='bert'):
        super().__init__()
        self.device = device
        
        # Warning: NSP only works with one of QDQBertConfig, FNetConfig, MobileBertConfig, MegatronBertConfig, BertConfig
        if model_name == 'bert':
            config = AutoConfig.from_pretrained('bert-base-cased')
        else:
            raise NotImplementedError("Model not implemented for NSP", model_name)
        
        self.tokenizer = AutoTokenizer.from_pretrained(config._name_or_path)
        self.model = AutoModelForNextSentencePrediction.from_config(config).to(device)     

        self.f_loss = torch.nn.MSELoss()
        optim_params = self.parameters()
        self.optimizer = torch.optim.Adam(optim_params, lr=1e-4)

    def reset_hidden(self, batch_size=0):
        pass

    def forward(self, state: str, cmd: str, no_grad: bool=True, **kwargs):
        """
        Perform forward pass of the next sentence prediction for the input `state` and command `cmd`.

        Args:
            state(str) : The state string.
            cmd(str) : The command to be evaluated with state.
        
        Returns:
            q_value(float) : The q-value associated with `state` and `cmd`.
            hidden_state(None) : For compatibility (unused).
        """
        if no_grad:
            with torch.no_grad():  
                encoding = self.tokenizer(state, cmd, return_tensors='pt', padding=True, truncation=True).to(self.device)
                outputs = self.model(**encoding)
        else:
                encoding = self.tokenizer(state, cmd, return_tensors='pt', padding=True, truncation=True).to(self.device)
                outputs = self.model(**encoding)
        # Output logits for NSP is (batch_size, num_labels) where num_labels==2 by default and are the logits of 
        # the sequence classification, 
        # 0 is the logit for sentence b not following a, 1 is the logit for sentence b following a.
        q_value = outputs.logits[:, 1]
        return q_value, None     

# Implementation based on the LMScorer in https://github.com/simonepri/lm-scorer
class LMCommandScorer(nn.Module):
    def __init__(self, tokenizer, device, lm_type="gpt2"):
        super(LMCommandScorer, self).__init__()
        # Use pretrained models
        self.device = device
        self.lm_type = lm_type
        self.tokenizer = tokenizer
        if lm_type == "gpt2":
            from transformers import GPT2LMHeadModel
            # self.lm = GPT2LMHeadModel.from_pretrained('gpt2')
            self.lm = GPT2LMHeadModel.from_pretrained('utils/lm/gpt2')
            self.lm.resize_token_embeddings(len(self.tokenizer))
        elif lm_type == "bert":
            from transformers import BertForNextSentencePrediction
            # Next sentence prediction rather than the sentence probabilty
            self.lm = BertForNextSentencePrediction.from_pretrained('bert-base-uncased')
            # self.lm = BertForMaskedLM.from_pretrained('bert-base-uncased')
        self.lm.eval() # test mode by default for the pretrained language model
        self.state_hidden = None

    def forward(self, obs, obs_mask, commands, commands_mask):
        batch_size = obs.size(0)
        nb_cmds = commands.size(1)
        probs = 0
        with torch.no_grad():
            if self.lm_type == "gpt2":
                loss, logits, _ = self.lm(obs, labels=obs) # cannot use past=obs since obs is too long than max_tokens =1064
                logits = logits[:, -1, :] # Logit for the last token
                logits[:, self.tokenizer.pad_token_id] = float("-inf")
                logits = logits.expand(obs.size(0), nb_cmds, commands.size(2), -1)

                # loss, logits, _ = self.lm(commands, labels=commands,
                #                           past=tuple(sh.expand(-1, nb_cmds, -1, -1, -1) for sh in state_hidden))
                # logits[:, :, :, self.tokenizer.pad_token_id] = float("-inf")

                scores = logits.gather(3, commands.unsqueeze(-1)).squeeze(-1) - logits.logsumexp(-1)
                scores[scores == float("-Inf")] = 0
                scores = scores.sum(-1).exp()*(commands_mask.sum(dim=2) > 0).float()
                probs = scores / scores.sum(-1)
            elif self.lm_type == "bert":
                obs_encoding = torch.stack([obs] * nb_cmds, dim=1)
                input_encoding = torch.cat([obs_encoding, commands[:, :, 1:]], dim=-1)
                input_encoding = input_encoding.view(batch_size*nb_cmds,-1)
                token_type_ids = torch.cat([torch.zeros_like(obs_encoding), torch.ones_like(commands[:, :, 1:])], dim=-1)
                token_type_ids = token_type_ids.view(batch_size*nb_cmds,-1)
                attention_mask = torch.cat([torch.stack([obs_mask] * nb_cmds, dim=1), commands_mask[:, :, 1:]], dim=-1).long()
                attention_mask = attention_mask.view(batch_size*nb_cmds,-1)
                logits = self.lm(input_ids=input_encoding,token_type_ids=token_type_ids,attention_mask=attention_mask)[0]
                scores = logits.view(batch_size,nb_cmds,-1)[:,:,0]
                probs = F.softmax(scores,dim=1)
            # probs = masked_softmax(scores.sum(-1), commands_mask.sum(dim=2) > 0, dim=1)  # batch x cmds
            index = probs.multinomial(num_samples=1).unsqueeze(0)
        return probs, index

    def reset_hidden(self,batch_size):
        self.state_hidden = None


class CommandScorerWithKG(nn.Module):
    def __init__(self, word_emb, graph_emb, graph_type,comb_type, graph_only, action_score_type, hidden_size,
                 attention_type, dropout_ratio, device):
        super(CommandScorerWithKG, self).__init__()
        # self.embedding = nn.Embedding.from_pretrained(emb_weights)

        self.device = device
        self.hidden_size = hidden_size
        self.graph_only = graph_only
        self.action_score_type = action_score_type
        self.attention_type = attention_type

        self.dropout_ratio = dropout_ratio # *
        self.n_heads = 1 # *
        self.use_hints = True # *
        self.bidirectional = True
        self.graph_type = graph_type
        self.comb_type = comb_type

        n_factor = 2  # command+obs
        if self.graph_only:
            n_factor = 1 # command

        bi_factor = (2 if self.bidirectional else 1) # hidden size multiplier when bidirectional is used

        if isinstance(word_emb, str):
            if word_emb == 'bert':
                from transformers import BertModel
                self.word_embedding = BertModel.from_pretrained('bert-base-uncased')
                self.word_embedding_size = 768
                self.word_embedding.eval()
            elif word_emb == 'gpt2':
                from transformers import GPT2Model
                self.word_embedding = GPT2Model.from_pretrained('gpt2')
                self.word_embedding.resize_token_embeddings(self.word_embedding.config.vocab_size+1)
                self.word_embedding_size = 768
                self.word_embedding.eval()
        else:
            self.word_embedding = PretrainedEmbeddings(word_emb, False)
            self.word_embedding_size = self.word_embedding.dim  # *
        self.word_embedding_prj = torch.nn.Linear(self.word_embedding_size, self.hidden_size, bias=False)
        if not self.bidirectional:
            self.word_hint_prj = torch.nn.Linear(self.hidden_size * 2, self.hidden_size, bias=False)

        self.graph_embedding = None
        if graph_emb is not None and ('local' in self.graph_type or 'world' in self.graph_type):
            # self.graph_embedding = PretrainedEmbeddings(graph_emb, True)
            self.graph_embedding = PretrainedEmbeddings(graph_emb, False)
            self.graph_embedding_size = self.graph_embedding.dim
            self.graph_embedding_prj = torch.nn.Linear(self.graph_embedding_size, self.hidden_size, bias=False)
            if not self.bidirectional:
                self.graph_hint_prj = torch.nn.Linear(self.hidden_size*2, self.hidden_size, bias=False)

        # Encoder for th observation
        self.encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True, bidirectional= self.bidirectional)
        # Encoder for the commands
        self.cmd_encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True, bidirectional= self.bidirectional)

        # RNN that keeps track of the encoded state over time
        self.state_gru = nn.GRU(hidden_size*bi_factor, hidden_size*bi_factor, batch_first=True)

        self.kg_word_encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True)
        self.kg_graph_encoder_gru = nn.GRU(hidden_size, hidden_size, batch_first=True)

        if 'local' in self.graph_type and 'world' in graph_type:
            if self.comb_type == 'coattn':
                self.coattention = GraphCoAttention(block_hidden_dim=hidden_size*bi_factor,
                                                    dropout=self.dropout_ratio, attention_type=self.attention_type)
            self.state_self_attention = SelfAttention(hidden_size * bi_factor, hidden_size * bi_factor, self.n_heads,
                                                      self.dropout_ratio)
            self.state_prj = torch.nn.Linear(hidden_size * bi_factor * 2, hidden_size * bi_factor, bias=False)

        if 'world' in self.graph_type:
            self.wattention = CQAttention(block_hidden_dim=hidden_size * bi_factor,
                                          dropout=self.dropout_ratio, attention_type=self.attention_type)
            self.wattention_prj = torch.nn.Linear(hidden_size * bi_factor * 4, hidden_size * bi_factor, bias=False)

            n_factor += 1
            self.worldkg_gcn = StackedGraphConvolution(hidden_size, [hidden_size]*5, self.dropout_ratio)
            # self.worldkg_gat = GAT(hidden_size, hidden_size, self.dropout_ratio, attention_type=self.attention_type,
            #                        alpha=0.2, nheads=self.n_heads)
            self.worldkg_attention_prj = torch.nn.Linear(hidden_size*bi_factor * 4, hidden_size*bi_factor, bias=False)
            self.world_self_attention = SelfAttention(hidden_size*bi_factor, hidden_size*bi_factor, self.n_heads, self.dropout_ratio)
            self.general_world_attention = Attention(hidden_size * bi_factor * 2, hidden_size * bi_factor)  # Gene
        if 'local' in graph_type:
            self.lattention = CQAttention(block_hidden_dim=hidden_size * bi_factor,
                                          dropout=self.dropout_ratio, attention_type=self.attention_type)
            self.lattention_prj = torch.nn.Linear(hidden_size * bi_factor * 4, hidden_size * bi_factor, bias=False)

            n_factor += 1 if self.comb_type != 'merge' else 0
            # self.localkg_gcn = StackedGraphConvolution(hidden_size, [hidden_size]*5)
            self.localkg_gat = GAT(hidden_size, hidden_size, self.dropout_ratio, attention_type=self.attention_type,
                                   alpha=0.2, nheads=self.n_heads)
            self.localkg_attention_prj = torch.nn.Linear(hidden_size * bi_factor * 4, hidden_size * bi_factor, bias=False)
            self.local_self_attention = SelfAttention(hidden_size*bi_factor, hidden_size*bi_factor, self.n_heads, self.dropout_ratio)
            self.general_local_attention = Attention(hidden_size * bi_factor * 2, hidden_size * bi_factor)  # Gene
        # self.general_attention = Attention(hidden_size * bi_factor*2,hidden_size * bi_factor) # General attention from [cmd + obs ==> graph_nodes]

        # For Stacked GRU
        self.state_hidden = []

        # Attention Scores
        self.world_attention = None
        self.local_attention = None
        self.coatt_scores = None
        # self.obs2kg_attention = torch.nn.Linear(hidden_size * bi_factor, hidden_size * bi_factor, bias=False)
        self.critic = nn.Linear(hidden_size*bi_factor, 1)

        if self.action_score_type != 'relevance':
            self.att_cmd = nn.Sequential(nn.Linear(hidden_size * bi_factor * n_factor, hidden_size * bi_factor),
                                         nn.ReLU(),
                                         nn.Linear(hidden_size * bi_factor,1))
        self.count = 1

    def forward(self, obs, commands, commands_mask, local_graph, local_hints, local_adj, world_graph, world_hints, world_adj, **kwargs):
        input_length = obs.size(1)
        batch_size = obs.size(0)
        nb_cmds = commands.size(1)
        cmd_len = commands.size(2)
        cmd_selector_input = []

        # Observed State
        embedded = self.word_embedding(obs) # batch x word x emb_size
        # Check if embedded is a tuple
        if isinstance(embedded,tuple):
            embedded = embedded[0]
        embedded = self.word_embedding_prj(embedded) # batch x word x hidden
        encoder_output, encoder_hidden = self.encoder_gru(embedded) # encoder_hidden 1/2 x batch x hidden
        encoder_hidden = encoder_hidden.permute(1, 0, 2).reshape(encoder_hidden.shape[1], 1, -1) if \
                        encoder_hidden.shape[0] == 2 else encoder_hidden
        if self.state_hidden is None:
            # self.state_hidden = torch.zeros(1, batch_size, self.hidden_size, device=self.device)
            self.state_hidden = torch.zeros_like(encoder_hidden)
        state_output, state_hidden = self.state_gru(encoder_hidden, self.state_hidden)
        with torch.no_grad():
            self.state_hidden = state_hidden.detach()
            # self.state_hidden = state_hidden.clone().detach()

        value = self.critic(state_output)
        state_hidden = state_hidden.transpose(0, 1).contiguous().squeeze(1) # batch x hidden

        # Commands/Actions
        commands = commands.view(batch_size * nb_cmds, commands.size(2))
        cmds_embedding = self.word_embedding(commands)
        if isinstance(cmds_embedding,tuple):
            cmds_embedding = cmds_embedding[0]
        cmds_embedding = self.word_embedding_prj(cmds_embedding)
        # cmds_embedding = cmds_embedding.view(batch_size * nb_cmds, commands.size(2),
        #                                      self.hidden_size)  # [batch-ncmds] x nentities x hidden_size
        _, cmds_encoding = self.cmd_encoder_gru.forward(cmds_embedding)  # 1/2 x [batch-ncmds] x hidden
        cmds_encoding = cmds_encoding.permute(1, 0, 2).reshape(1, cmds_encoding.shape[1], -1) if \
            cmds_encoding.shape[0] == 2 else cmds_encoding
        cmds_encoding = cmds_encoding.squeeze(0)
        cmds_encoding = cmds_encoding.view(batch_size, nb_cmds, self.hidden_size * (2 if self.bidirectional else 1))
        cmd_selector_input.append(cmds_encoding)  # batch x cmds x hidden

        query_encoding = torch.cat(
            [cmds_encoding, torch.stack([state_hidden] * nb_cmds, dim=1)], dim=-1)  # batch x cmds x hidden*2

        if torch.any(torch.isnan(encoder_hidden)):
            print("error")

        # Local Graph
        localkg_encoding = torch.FloatTensor()
        worldkg_encoding = torch.FloatTensor()
        if 'local' in self.graph_type and local_graph.nelement() > 0:
            # graph # num_nodes x entities
            localkg_embedded = self.word_embedding(local_graph)  # nodes x entities x hidden+
            if isinstance(localkg_embedded, tuple):
                localkg_embedded = localkg_embedded[0]
            localkg_embedded = self.word_embedding_prj(localkg_embedded) #  nodes x  entities x hidden
            localkg_embedded = localkg_embedded.mean(1) # nodes x hidden
            localkg_embedded = torch.stack([localkg_embedded]*batch_size,0) # batch x nodes x hidden # TODO
            localkg_encoding = self.localkg_gat(localkg_embedded, local_adj.float())

            if self.use_hints:
                # Get hint with word_embedding ids tensor
                hints_embedded = self.word_embedding(local_hints)
                if isinstance(hints_embedded, tuple):
                    hints_embedded = hints_embedded[0]
                hints_embedded = self.word_embedding_prj(hints_embedded)
                _, hint_encoding = self.kg_word_encoder_gru(hints_embedded)
                hint_encoding = hint_encoding.squeeze(0)

                localkg_encoding = torch.cat(
                    [localkg_encoding, torch.stack([hint_encoding.squeeze(1)] * local_graph.shape[0], dim=1)], dim=-1)
                if not self.bidirectional:
                    localkg_encoding = self.word_hint_prj(localkg_encoding)

        # World Graph
        if 'world' in self.graph_type and self.graph_embedding and world_graph.nelement() > 0:
            # graph # num_nodes x entities
            worldkg_embedded = self.graph_embedding(world_graph)  # nodes x entities x hidden+
            if isinstance(worldkg_embedded, tuple):
                worldkg_embedded = worldkg_embedded[0]
            worldkg_embedded = self.graph_embedding_prj(worldkg_embedded) #  nodes x  entities x hidden
            worldkg_embedded = worldkg_embedded.mean(1) # nodes x hidden
            worldkg_embedded = torch.stack([worldkg_embedded]*batch_size,0) # batch x nodes x hidden # TODO
            worldkg_encoding = self.worldkg_gat(worldkg_embedded, world_adj.float())

            if self.use_hints:
                # Get hint with graph_embedding ids tensor
                hints_embedded = self.graph_embedding(world_hints)
                if isinstance(hints_embedded, tuple):
                    hints_embedded = hints_embedded[0]
                hints_embedded = self.graph_embedding_prj(hints_embedded)
                _, hint_encoding = self.kg_graph_encoder_gru(hints_embedded)
                hint_encoding = hint_encoding.squeeze(0)

                worldkg_encoding = torch.cat(
                    [worldkg_encoding, torch.stack([hint_encoding.squeeze(1)] * world_graph.shape[0], dim=1)], dim=-1)
                if not self.bidirectional:
                    worldkg_encoding = self.graph_hint_prj(worldkg_encoding)

        if 'local' in self.graph_type and localkg_encoding.nelement() > 0:
            if 'world' in self.graph_type and worldkg_encoding.nelement() > 0: # graphtype = local+world
                # State Self attention
                # TODO: get batch obs mask info from the agent.py

                mask = torch.ones((batch_size, input_length), device=self.device, requires_grad=False).float()
                mask_squared = torch.bmm(mask.unsqueeze(-1), mask.unsqueeze(1)).byte()
                state_encoding, _ = self.state_self_attention(
                    encoder_output, mask_squared, encoder_output,
                    encoder_output)  # batch x #node x hidden

                # State-> World: State-based attention over world graph
                worldkg_encoding = self.wattention(worldkg_encoding, state_encoding, world_adj.sum(dim=2) > 0, mask)
                worldkg_encoding = self.worldkg_attention_prj(worldkg_encoding)

                # State-> Local: State-based attention over local graph
                localkg_encoding = self.lattention(localkg_encoding, state_encoding, local_adj.sum(dim=2) > 0, mask)
                localkg_encoding = self.localkg_attention_prj(localkg_encoding)

                # mask = torch.ones((batch_size, 1), device=self.device, requires_grad=False).byte()
                # state_hidden = state_hidden.unsqueeze(1)  # batch x 1 x hidden

                # # State-> World: State-based attention over world graph
                # obs_encoding1 = self.wattention(state_hidden, worldkg_encoding, mask, world_adj.sum(dim=2) > 0)
                # obs_encoding1 = self.wattention_prj(obs_encoding1)
                # worldkg_encoding = self.wattention(worldkg_encoding, state_hidden, world_adj.sum(dim=2) > 0, mask)
                # worldkg_encoding = self.worldkg_attention_prj(worldkg_encoding)
                # # obs_encoding1 = obs_encoding1.squeeze(1)  # batch x hidden
                #
                # # State-> Local: State-based attention over local graph
                # obs_encoding2 = self.lattention(state_hidden, localkg_encoding, mask, local_adj.sum(dim=2) > 0)
                # obs_encoding2 = self.lattention_prj(obs_encoding2)
                # localkg_encoding = self.lattention(localkg_encoding, state_hidden, local_adj.sum(dim=2) > 0, mask)
                # localkg_encoding = self.localkg_attention_prj(localkg_encoding)
                # obs_encoding2 = obs_encoding2.squeeze(1)  # batch x hidden

                # state_hidden = torch.cat([obs_encoding1,obs_encoding2],dim=-1)
                # state_hidden = self.state_prj(state_hidden)
                # state_hidden = state_hidden.squeeze(1)  # batch x hidden

                # default initial setting to self.comb_type == 'indep':
                if self.comb_type == 'coattn':
                    local2world_encoding, world2local_encoding, coatt_scores = self.coattention(localkg_encoding, worldkg_encoding,
                                                                                  local_adj.sum(dim=2) > 0,
                                                                                  world_adj.sum(dim=2) > 0)
                    self.coatt_scores = coatt_scores.clone().detach()
                    local2world_encoding = self.localkg_attention_prj(local2world_encoding)
                    world2local_encoding = self.worldkg_attention_prj(world2local_encoding)
                else:
                    local2world_encoding = localkg_encoding
                    world2local_encoding = worldkg_encoding
                # mask = torch.ones(batch_size, 1, local_graph.size(0), device=self.device, dtype=torch.byte)

                # Local Graph Representation
                if self.comb_type != 'merge':
                    local_nodes = local_adj.sum(dim=2)
                    m1 = local_nodes.unsqueeze(-1).float()
                    m2 = local_nodes.unsqueeze(1).float()
                    mask_squared = torch.bmm(m1, m2).byte()
                    local2world_encoding, _ = self.local_self_attention(
                        local2world_encoding, mask_squared, local2world_encoding, local2world_encoding) # batch x #node x hidden
                    # Option 1  (Uses state information only)
                    # Produces visually pleasing attention scores as it is computed for each observation.
                    # local_attention = torch.matmul(self.obs2kg_attention(state_hidden),
                    #                                local2world_encoding.transpose(1, 2))  # batch x 1 x nodes
                    # local_attention = local_attention.squeeze(1)  # batch x nodes
                    # local_attention = masked_softmax(local_attention, dim=1)

                    # localkg_representation = torch.matmul(local_attention, local2world_encoding)
                    # localkg_representation = localkg_representation.squeeze(1)
                    # self.local_attention = local_attention.clone().detach()  # batch x nodes

                    # Option 2 (uses state and command)
                    localkg_representation, local_attention = self.general_local_attention(query_encoding, local2world_encoding) # batch x cmds x hidden
                    self.local_attention = local_attention.clone().detach() # batch x nodes
                    localkg_representation = localkg_representation.squeeze(1)
                    cmd_selector_input.append(localkg_representation)  # batch x cmds x hidden

                # World Graph Representation
                world_nodes = world_adj.sum(dim=2)  # batch x nworld
                m1 = world_nodes.unsqueeze(-1).float()
                m2 = world_nodes.unsqueeze(1).float()
                mask_squared = torch.bmm(m1,m2).byte()
                world2local_encoding, _ = self.world_self_attention(
                    world2local_encoding, mask_squared, world2local_encoding, world2local_encoding) # batch x #node x hidden
                # Option 1
                # Produces visually pleasing attention scores as it is computed for each observation.
                # world_attention = torch.matmul(self.obs2kg_attention(state_hidden),
                #                                world2local_encoding.transpose(1, 2))  # batch x 1 x nodes
                # world_attention = world_attention.squeeze(1)  # batch x nodes
                # world_attention = masked_softmax(world_attention, dim=1)
                # worldkg_representation = torch.matmul(world_attention, world2local_encoding)
                # worldkg_representation = worldkg_representation.squeeze(1)
                # self.world_attention = world_attention.clone().detach()
                #
                # cmd_selector_input.append(torch.stack([localkg_representation] * nb_cmds, 1))  # batch x cmds x hidden
                # cmd_selector_input.append(torch.stack([worldkg_representation] * nb_cmds, 1))  # batch x cmds x hidden

                # Option 2
                worldkg_representation, world_attention = self.general_world_attention(query_encoding, world2local_encoding)
                self.world_attention = world_attention.clone().detach()
                cmd_selector_input.append(worldkg_representation)  # batch x cmds x hidden

                # if self.count % 1 == 0:
                #     print(str(self.world_attention.data.numpy()) + '\n Sum:' + str(
                #         self.world_attention.data.numpy().sum()) + '\n Max:' + str(
                #         self.world_attention.data.numpy().max()) + '\n Min:' + str(
                #         self.world_attention.data.numpy().min()))
            else: # graphtype = local only
                mask = torch.ones((batch_size,1), device=self.device, requires_grad=False).byte()
                state_hidden = state_hidden.unsqueeze(1) # batch x 1 x hidden
                obs_encoding = self.lattention(state_hidden, localkg_encoding, mask, local_adj.sum(dim=2) > 0)
                obs_encoding = self.lattention_prj(obs_encoding)
                localkg_encoding = self.lattention(localkg_encoding, state_hidden, local_adj.sum(dim=2) > 0, mask)
                localkg_encoding = self.localkg_attention_prj(localkg_encoding)
                state_hidden = obs_encoding.squeeze(1) # batch x hidden
                # state_hidden = state_hidden.squeeze(1)  # batch x hidden

                local_nodes = local_adj.sum(dim=2)
                m1 = local_nodes.unsqueeze(-1).float()
                m2 = local_nodes.unsqueeze(1).float()
                mask_squared = torch.bmm(m1, m2).byte()
                local2obs_encoding, _ = self.local_self_attention(
                    localkg_encoding, mask_squared, localkg_encoding, localkg_encoding)

                # Option 1
                # local_attention = torch.matmul(self.obs2kg_attention(state_hidden),
                #                                local2obs_encoding.transpose(1, 2))  # batch x 1 x nodes
                # local_attention = local_attention.squeeze(1)  # batch x nodes
                # self.local_attention = masked_softmax(local_attention, dim=1)
                # localkg_representation = torch.matmul(self.local_attention, local2obs_encoding)
                # localkg_representation = localkg_representation.squeeze(1)

                # Option 2
                localkg_representation, local_attention = self.general_local_attention(query_encoding, local2obs_encoding)
                self.local_attention = local_attention.clone().detach()
                localkg_representation = localkg_representation.squeeze(1)

                cmd_selector_input.append(localkg_representation)

        elif 'world' in self.graph_type and worldkg_encoding.nelement() > 0: # graphtype = world only
            mask = torch.ones((batch_size, 1), device=self.device, requires_grad=False).byte()
            state_hidden = state_hidden.unsqueeze(1)
            obs_encoding = self.wattention(state_hidden, worldkg_encoding,mask,world_adj.sum(dim=2)>0)
            obs_encoding = self.wattention_prj(obs_encoding)
            worldkg_encoding = self.wattention(worldkg_encoding, state_hidden,world_adj.sum(dim=2)>0, mask)
            worldkg_encoding = self.worldkg_attention_prj(worldkg_encoding)
            state_hidden = obs_encoding.squeeze(1) # batch x hidden
            # state_hidden = state_hidden.squeeze(1)  # batch x hidden

            world_nodes = world_adj.sum(dim=2)  # batch x nworld
            m1 = world_nodes.unsqueeze(-1).float()
            m2 = world_nodes.unsqueeze(1).float()
            mask_squared = torch.bmm(m1, m2).byte()
            world2obs_encoding, _ = self.world_self_attention(
                worldkg_encoding, mask_squared, worldkg_encoding, worldkg_encoding)

            # Option 1
            # world_attention = torch.matmul(self.obs2kg_attention(state_hidden),
            #                                world2obs_encoding.transpose(1, 2))  # batch x 1 x nodes
            # world_attention = world_attention.squeeze(1)  # batch x nodes
            # self.world_attention = masked_softmax(world_attention, dim=1)
            # worldkg_representation = torch.matmul(self.world_attention, world2obs_encoding)
            # worldkg_representation = worldkg_representation.squeeze(1)

            # Option 2
            worldkg_representation, world_attention = self.general_world_attention(query_encoding, world2obs_encoding)
            self.world_attention = world_attention.clone().detach()
            # if self.count % 1 == 0:
            #     print(str(self.world_attention.data.numpy()) + '\n Sum:' + str(
            #         self.world_attention.data.numpy().sum()) + '\n Max:' + str(
            #         self.world_attention.data.numpy().max()) + '\n Min:' + str(
            #         self.world_attention.data.numpy().min()))

            cmd_selector_input.append(worldkg_representation)

        self.count += 1

        # Scored Commands History
        # scored_cmd_selector_input = torch.tensor([], device=self.device)
        # if self.scmd_embedding is not None:
        #     scored_cmd_selector_input = torch.zeros((1, batch_size, nb_cmds, self.hidden_size), device=self.device)
        # kg_scored_cmd_selector_input = torch.tensor([], device=self.device)
        # if self.kg_scmd_embedding is not None:
        #     kg_scored_cmd_selector_input = torch.zeros((1, batch_size, nb_cmds, self.hidden_size), device=self.device)
        #
        # if scored_commands.nelement() > 0:
        #     if self.scmd_embedding is not None:
        #         scored_cmds_embedding = self.scmd_embedding.forward(scored_commands)
        #         _, scored_cmds_encoding_last_states = self.scored_cmd_encoder_gru.forward(
        #             scored_cmds_embedding)  # 1 x cmds x hidden
        #         scored_cmd_selector_input = torch.stack([scored_cmds_encoding_last_states] * nb_cmds,
        #                                             2)  # 1 x batch x cmds x hidden
        #
        # if kg_scored_commands.nelement() > 0:
        #     if self.kg_scmd_embedding is not None:
        #         kg_scored_cmds_embedding = self.kg_scmd_embedding.forward(kg_scored_commands)
        #         _, kg_scored_cmds_encoding_last_states = self.kg_scored_cmd_encoder_gru.forward(
        #             kg_scored_cmds_embedding)  # 1 x cmds x hidden
        #         kg_scored_cmd_selector_input = torch.stack([kg_scored_cmds_encoding_last_states] * nb_cmds,
        #                                               2)  # 1 x batch x cmds x hidden
        # cmd_selector_input.append(scored_cmd_selector_input)
        # cmd_selector_input.append(kg_scored_cmd_selector_input)

        # Concatenate the observed state (required) and command (required) and scored command history (optional) encodings
        # with kg-based encodings for commnads (optional) and scored command history (optional).
        # State rpresentaton for all types of agents

        # Compute one score per command

        if self.action_score_type == 'relevance':
            # Compute one score per command  if DRRN
            state_hidden = state_hidden.unsqueeze(1)
            scores = torch.bmm(cmds_encoding, state_hidden.transpose(2,1))
            for input_encoding in cmd_selector_input[1:]:
                scores += torch.bmm(input_encoding, state_hidden.transpose(2,1))
            scores = scores.squeeze(-1)
        else: # default linear type
            if not self.graph_only:
                cmd_selector_input.append(torch.stack([state_hidden] * nb_cmds, 1))  # batch x cmds x hidden
            cmd_selector_new_input = torch.cat(cmd_selector_input, dim=-1)  # batch x ncmds x [hidden*nfactor]
            scores = self.att_cmd(cmd_selector_new_input).squeeze(-1)  # batch x ncmds

        commands = commands.view(batch_size, nb_cmds, cmd_len)
        probs = masked_softmax(scores, commands_mask.sum(dim=2) > 0, dim=1)  # batch x cmds
        index = probs.multinomial(num_samples=1).unsqueeze(0)  # batch x indx
        m = probs == 0.0
        if torch.any(torch.sum(m) > 0):
            probs.masked_fill_(m, 1e-16)

        return scores, probs, index, value

    def reset_hidden(self, batch_size):
        self.state_hidden = torch.zeros(1, batch_size, self.hidden_size * (2 if self.bidirectional else 1), device=self.device)

    def reset_hidden_per_batch(self, batch_id):
        self.state_hidden[:,batch_id,:] = torch.zeros(1, 1, self.hidden_size * (2 if self.bidirectional else 1), device=self.device)
