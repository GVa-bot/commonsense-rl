import torch
import numpy as np
from torch import optim
from textworld import EnvInfos
import networkx as nx
import torch.nn as nn
import torch.nn.functional as F
from typing import Mapping, Any
from collections import defaultdict
from transformers import GPT2Tokenizer, BertTokenizer
import scorer
import re
from utils.generic import load_embeddings, max_len, to_tensor,pad_listoflists,pad_batch_listoftensors, masked_softmax
from utils.textworld_utils import serialize_facts, process_full_facts, process_step_facts
from utils.kg import construct_graph, add_triplets_to_graph, shortest_path_subgraph, khop_neighbor_graph, ego_graph_seed_expansion
from utils.extractor import any_substring_extraction

from state_generator import AMRStateGenerator, GraphStateGenerator, HashcodeStateGenerator, SimpleStateGenerator, WordEmbeddingStateGenerator, SBERTStateGenerator, CALMStateGenerator
from scorer import CommandScorerWithLMOnly, CommandScorerWithMultipleChoice, CommandScorerWithNextSentencePrediction, CommandScorerWithLMEncoder
from perturbations import Paraphraser

# Agent must have train(), test(), act() functions and infos_to_request as properties

class BaseAgent:
    """ Base Agent Class. Should not be used by itself but extended by other agent classes."""
    UPDATE_FREQUENCY = 20
    LOG_FREQUENCY = 20
    GAMMA = 0.9

    def __init__(self, hidden_size=100, egreedy_epsilon=0.0, seed=42,
                 hist_scmds_size=1, device=None):
        self.type = "base"
        self.seed = seed
        self.hidden_size = hidden_size
        self.device = device
        self.init_epsilon = egreedy_epsilon
        self.epsilon = egreedy_epsilon
        self.mode = "test"
        self.model = None

        self._episode_has_started = False
        self.hist_scmds_size = hist_scmds_size
        self.stats = {"episode": defaultdict(list), "game": defaultdict(list)}

        self.memory = None

    @property
    def infos_to_request(self) -> EnvInfos:
        return EnvInfos(description=True, inventory=True, admissible_commands=True,won=True, lost=True,location = True,
                        last_action=True,game=True,facts=True,entities=True) # Last line needed for ground truth local graph
    
    def train(self, batch_size=1):
        self.mode = "train"
        self.model.train()
        self.epsilon = self.init_epsilon  # reset epsilon
        self.no_train_step = 0
        self.no_train_episodes = 0

    def test(self,batch_size=1):
        self.mode = "test"
        self.epsilon = 0  # Never select at random when testing
        self.model.eval()
        self.model.reset_hidden(batch_size)
    
    def act(self):
        pass

    def state_action_pairs(self, obs, infos, split_inventory=False):
        """
        Creates the state-action pairs in textual format.
        The `state` is defined by combining the observation, description and inventory into a list.
        The `actions` are defined as a list of admissible actions.
        Args:
            obs(str) : The description of the scene (observation).
            infos(dict) : TextWorld game info to get inventory from.
            split_inventory(bool) : If True, inventory is returned as a new list instead of being merged to `state`.
        
        Returns:
            state(list) : State as a string for each batch.
            actions(list) : List of admissible commands for each state in batch.
            inventory(list) : Inventory as a single string for each state in batch.
        """
        batch_size = len(obs)
        # Build agent's observation: feedback + look + inventory.
        if not split_inventory:
            state = ["%s\n%s\n%s" % (
                    obs[b],
                    infos['description'][b] if infos['description'][b] not in obs[b] else "",
                    infos['inventory'][b]
            ) for b in range(batch_size)]
        else:
            state = ["%s\n%s" % (
                    obs[b],
                    infos['description'][b] if infos['description'][b] not in obs[b] else ""  
            ) for b in range(batch_size)]
            inventory = ["\n".join(infos["inventory"][b]) for b in range(batch_size)]

        actions = infos["admissible_commands"]

        if split_inventory:
            return state, actions, inventory
        else:
            return state, actions

    def start_episode(self, batch_size):
        # Called at the beginning of each episode
        self._episode_has_started = True
        if self.mode == 'train':
            self.no_train_episodes += 1
            self.transitions = [[] for _ in range(batch_size)]
            self.stats["game"] = defaultdict(list)
        self.reset_parameters(batch_size)

    def end_episode(self):
        # Called at the end of each episode
        self._episode_has_started = False

        if self.mode == 'train':
            for k, v in self.stats["game"].items():
                self.stats["episode"][k].append(np.mean(v, axis=0))
            if self.no_train_episodes % self.LOG_FREQUENCY == 0:
                msg = "{}. ".format(self.no_train_episodes)
                msg += "  " + "  ".join("{}: {:5.2f}".format(k, np.mean(v,axis=0)) for k, v in self.stats["episode"].items())
                print(msg, end=" ")
                self.stats["episode"] = defaultdict(list) # reset stat

        self.reset_memory()

    def reset_memory(self):
        pass

    def reset_parameters(self, batch_size):
        # Called at the beginning of each batch
        self.agent_loc = ['' for _ in range(batch_size)]
        self.last_done = [False] * batch_size
        if self.mode == 'train':
            self.last_score = tuple([0.0] * batch_size)
            self.batch_stats = [{"max": defaultdict(list), "mean": defaultdict(list)} for _ in range(batch_size)]
        self.model.reset_hidden(batch_size)
        if self.type == 'oracle':
            self.objs, self.containers, self.objs_con_map = defaultdict(lambda: None), defaultdict(
                lambda: None), defaultdict(lambda: None)
            self.inventory_entities = defaultdict(lambda: None)

class LanguageAgent(BaseAgent):
    """
    Implements the LanguageAgent, the semantics aware RL agent for text-based games.

    Attributes:
        encoder_type(str) : The type of language encoder to use as state generator.
        scorer_type(str) : The type of scorer to use as action scorer.
        state_generator(BaseStateGenerator) : A generator for the current game state.
        scorer(Scorer) : A scorer function.
        memory(list) : Stores the list of transitions experienced by the agent.
    """

    def __init__(self, encoder_type='minilm', device=None, scorer_type='lm-encoder',
                 default_pooling='mean',
                 train_lm=False,
                 gamma=0.5, e_decay=0.01,
                 lr=1e-4,
                 paraphraser=None,
                 pre_trained_weights=None,
                 scorer_hidden_size=128,
                 **kwargs):
        super().__init__(device=device, **kwargs)
        self.encoder_type = encoder_type
        self.type = 'LanguageAware'
        self.scorer_type=scorer_type
        self.device = device
        self.gamma = gamma
        self.e_decay = e_decay
        self.paraphraser = paraphraser

        if encoder_type == 'roberta':
            model_name = 'sentence-transformers/all-distilroberta-v1'
        elif encoder_type == 'mpnet':
            model_name = 'sentence-transformers/all-mpnet-base-v2'
        elif encoder_type == 'minilm' or encoder_type=='sbert':
            model_name = 'sentence-transformers/all-MiniLM-L12-v2'
        elif encoder_type == 'bert':
            model_name = 'sentence-transformers/multi-qa-distilbert-cos-v1'
        elif encoder_type == 'albert':
            model_name = 'sentence-transformers/paraphrase-albert-small-v2'
        elif encoder_type == 't5':
            model_name = 't5-base'
        elif encoder_type == 'xlnet':
            model_name = 'xlnet-base-cased'
        elif encoder_type == 'roberta-lora':
            model_name = 'roberta-lora'
        elif encoder_type == 'hash':
            model_name = 'hash'
        elif encoder_type == "calm":
            model_name = "calm"
        elif encoder_type == "simple":
            model_name = "simple"
        
        self.model_name = model_name

        if encoder_type in {'sbert', 'roberta', 'mpnet', 'minilm', 'bert', 'albert', 't5', 'xlnet'}:
            self.state_generator = SBERTStateGenerator(device=device, default_pooling=default_pooling, model_name=model_name)
        elif encoder_type == "roberta-lora":
            self.state_generator = SBERTStateGenerator(device=device, default_pooling=default_pooling, model_name=model_name, use_lora=True)
        elif encoder_type == 'fasttext':
            self.state_generator = WordEmbeddingStateGenerator(device=device)
        elif encoder_type == 'wikipedia2vec':
            self.state_generator = WordEmbeddingStateGenerator(device=device,
                                                                input_path='./wordvectors/enwiki_20180420_100d.vec')
        elif encoder_type == 'hash':
            self.state_generator = HashcodeStateGenerator(device=device, **kwargs)
        elif encoder_type == 'simple':
            self.state_generator = SimpleStateGenerator(device=device, **kwargs)
        elif encoder_type == 'amr':
            self.state_generator = AMRStateGenerator(device=device)
        elif encoder_type =='amr-lm':
            self.state_generator = AMRStateGenerator(device=device, amr_only=False)
        elif encoder_type == 'graph':
            self.state_generator = GraphStateGenerator(device=device)
        elif encoder_type == 'graph-lm':
            self.state_generator = GraphStateGenerator(device=device, use_text_encoder=True)
        elif encoder_type == "calm":
            self.state_generator = CALMStateGenerator(device=device)
        else:
            raise NotImplementedError("Invalid encoder type", encoder_type)

        self.cmds_generator = self.state_generator  # Maybe a different command generator can be used in the future
        
        # Get the dimensions of the state and command vectors
        self.state_dim = self.state_generator("Sample observation").shape[1]
        self.cmd_dim = self.cmds_generator("Sample command").shape[1]

        # Type of scorer to use.
        if scorer_type == 'lm-encoder':
            self.scorer = CommandScorerWithLMEncoder(self.state_generator, device=device, train_lm=train_lm, lr=lr, hidden_size=scorer_hidden_size)
        elif scorer_type == 'lm-only':
            self.scorer = CommandScorerWithLMOnly(self.state_generator, device=device, hidden_size=scorer_hidden_size)
        elif scorer_type == 'mc':
            self.scorer = CommandScorerWithMultipleChoice(device, model_name=encoder_type, hidden_size=scorer_hidden_size)
        elif scorer_type == 'nsp':
            self.scorer = CommandScorerWithNextSentencePrediction(device, model_name=encoder_type, hidden_size=scorer_hidden_size)
        
        if pre_trained_weights:
            self.scorer.load_state_dict(pre_trained_weights)
        
        self.experience_memory = list() # Stores gameplay experience.

        if self.paraphraser:
            self.paraphrase_cache = dict()  # Stores paraphrased observations.
            self.paraphrase_loss = nn.CosineEmbeddingLoss()
            self.paraphrase_optim = torch.optim.Adam(self.scorer.parameters(), lr=1e-5)
            self.paraphrase_scorer = nn.CosineSimilarity(dim=1)
            self.paraphrase_sims = list()

        self.model = self.scorer

    def reset_memory(self):
        """
        Resets the agent's memory. The memory holds the state representation, action representation,
        reward and next state representation, all serialized in to a single vector.
        State and action reps are vectors, reward is a scalar, a_t1 is a vector.
        The shape of a memory entry is then (3*self.state_dim + self.cmd_dim + 1).
        """
        # self.memory = torch.zeros((self.memory_size, 3*self.state_dim+self.cmd_dim+1)).to(self.device)
        # self.memory_top = 0
        # self.memory_start = 0

        self.experience_memory = list()

    def memory_get(self, i):
        """
        Returns the de-serialized memory entry `i`.

        Args:
            i(int) : The memory position to retrieve.
        
        Returns:
            s_t(torch.Tensor) : Representation of the current state s_t.
            a_t(torch.Tensor) : Representation of the current action a_t.
            r_t(float) : The current reward.
            s_t1(torch.Tensor) : The state after performing action a_t in state s_t.
            a_t1(torch.Tensor) : The action chosen at time t+1.
        """

        if i < self.memory_size:
            x = self.memory[i]
        else:
            raise IndexError("Invalid memory index", i)
        
        if torch.all(x == 0):
            raise ValueError("Memory entry is all zeroes", i, ". Using empty memory?")

        # This can be changed by applying binary masks.
        v = self.memory[i]
        s_t = v[:self.state_dim]
        a_t = v[self.state_dim:self.state_dim+self.cmd_dim]
        r_t = v[self.state_dim+self.cmd_dim:self.state_dim+self.cmd_dim+1]
        s_t1 = v[2*self.state_dim+self.cmd_dim+1:2*self.state_dim+self.cmd_dim+1+self.state_dim]
        a_t1 = v[-self.state_dim]

        return s_t, a_t, r_t, s_t1, a_t1
    
    def memory_push(self, s_t, a_t, r_t, s_t1, a_t1):
        """
        Push entry into memory.

        Args:
            s_t(torch.Tensor) : The current state vector.
            a_t(torch.Tensor) : The current action vector.
            r_t(float) : The current reward.
            s_t1(torch.Tensor) : The next state s_{t+1}.
        """
        reward = torch.Tensor([r_t]).to(self.device)
        if self.memory_top < len(self.memory):
            v = torch.cat((s_t.ravel(), a_t.ravel(), reward.ravel(), s_t1.ravel(), a_t1.ravel())).to(self.device)
            self.memory[self.memory_top] = v
            self.memory_top += 1


    def state_action_pairs(self, obs, infos):
        return super().state_action_pairs(obs, infos)

    def get_state_representation(self, state: str):
        """
        Returns the state representation for state observation.

        Args:
            state(str) : The state (observation + inventory + others).
            infos(dict) : Infos from TextWorld environment.
        
        Returns:
            state_emb(torch.Tensor) : The computed state representation.
        """
        emb_state = self.state_generator.encode(state)
        return emb_state

    def paraphrase_training(self, state: str, action: str, paraphraser: Paraphraser, mode:str,
                            episode_no: int):
        """
        Performs paraphrasing training on the given observations and actions.
        By running the observation string through the paraphraser, a new observation is given.
        The state-action encoding of the new observation must be similar to the original one.
        Thus, we train the state_action_gru with a `CosineEmbeddingLoss` so that the final state embeddings
        be placed next to each other for the same original observation.

        Args:
            obs(str): The observation (batched).
            action(str): The corresponding action (batched).
            paraphraser(Paraphraser) : The model to use for paraphrasing.
            mode(str) : How to register the paraphrasing scores.
            episode_no(int) : The episode number to register.

        """
        batch_size = len(state)

        # If using cache
        # paraphrased = list()
        # for _, st in enumerate(state):
        #     if st not in self.paraphrase_cache:
        #         p = paraphraser.generate(st)
        #         self.paraphrase_cache[st] = p    
        #     paraphrased.append(self.paraphrase_cache[st])
        state_paraphrases = [paraphraser.generate(s) for s in state]
        orig_emb = self.scorer.encoder(state)  # Get the embeddings of the original states
        action_emb = self.scorer.encoder(action)
        x_o = torch.column_stack((orig_emb, action_emb))
        x_o = x_o.unsqueeze(1)  # Add sequence length dimension.

        _, orig_state_hidden = self.scorer.state_action_gru(x_o, self.scorer.state_hidden)
        
        for i in range(batch_size):
            p_emb = self.scorer.encoder(state_paraphrases[i])
            z = torch.row_stack([action_emb[i]] * len(p_emb))
            x_p = torch.column_stack((p_emb, z))
            x_p = x_p.unsqueeze(1)

            # Pass each paraphrase embedding through the GRU to get final representation
            for j, _x in enumerate(x_p):
                _, p_state_hidden = self.scorer.state_action_gru(_x, self.scorer.state_hidden[:, i])
                c = self.paraphrase_scorer(orig_state_hidden[:, i], p_state_hidden).detach().cpu().numpy()[0]
                # Stores (episode_no, mode, cosine_sim)
                self.paraphrase_sims.append((episode_no, mode, c))

    def act(self, obs: str, score: int, done: bool, infos: Mapping[str, Any], 
            scored_commands: list, action_sel_type =None,
            mode="train",
            choose_random_action=False,
            choose_top_prob=False,
            episode_no=0,
            ) -> int:
        """
        `LanguageAgent` performs an action.
        Uses the action scorer to predict q-values for the possible actions and returns
        the command corresponding to the action of highest q-value.
        Args:
            obs(str) : Current observation (scene description).
            score(int) : Current score (deprecated).
            done(bool) : `True` indicates the game is over.
            infos(dict) : Mapping of `str` to `Any`, obtained from gym.
            scored_commands(list) : The list of commands already scored.
            action_sel_type(str) : The method for selecting the action.
            mode(str) : Use to register the paraphrasing scores in each split (train, valid, test).
            choose_top_prob(bool) : If True, selects top action instead of sampling action from probabilities.
            episode_no(int) : The step number used for registering paraphrasing scores.

        Returns:
            command(int) : The index of the next action to take.
            state(torch.Tensor) : The state representation.
            action(torch.Tensor) : The action representation.
        """

        if np.all(done):
            return

        batch_size = len(obs)

        state, actions = self.state_action_pairs(obs, infos)

        for b in range(batch_size):  # Handle potentially empty lists of actions
            if len(actions[b]) == 0:
                actions[b].append("")

        if action_sel_type == 'random':  # perform random action
            rand_choice = torch.Tensor([torch.randint(0, len(actions[b]), (1,)) 
                                for b in range(batch_size)]).long().to(self.device)  # Make it an int tensor
            action = [actions[b][rand_choice[b]] for b in range(batch_size)]
            return action, state, actions, torch.zeros((batch_size,))

        if not self._episode_has_started:
            self.start_episode(batch_size)

        # Choose the best action
        # q_values, probs, action_indices, value = self.scorer(emb_state, emb_cmds)
        # For batch processing, we need to send one (state, cmd) pair at a time per batch.
        # Thus, if there are 8 batches, we send [8, 8] elements for batched input.
        max_n_actions = np.max([len(c) for c in actions])

        action_indices = [-1] * batch_size
        best_scores = [-1] * batch_size
        action_q_values = [list() for _ in range(batch_size)]
        for i in range(max_n_actions):
            input_states, input_cmds = list(), list()
            for b in range(batch_size):
                if i < len(actions[b]):
                    input_states.append(state[b])
                    input_cmds.append(actions[b][i])
                else:
                    input_states.append("[PAD]")
                    input_cmds.append("[PAD]")
        
            q_values, state_hidden = self.scorer(input_states, input_cmds)

            for b in range(batch_size):
                if input_cmds[b] != '[PAD]':
                    action_q_values[b].append(q_values[b])

                if q_values[b] > best_scores[b] and input_cmds[b] != '[PAD]':  # found better action value
                    best_scores[b] = q_values[b]
                    action_indices[b] = i

        # Sample action
        action_q_values = [torch.Tensor(x) for x in action_q_values]
        probs = [F.softmax(x, dim=0) for x in action_q_values]

        if self.mode == 'train' and not choose_top_prob:
            action_indices = torch.Tensor([p.multinomial(num_samples=1) if len(p) > 0 else -1 for p in probs]).long().to(self.device)
        else:
            action_indices = torch.Tensor([p.argmax() for p in probs]).long().to(self.device)  # Choose the best predicted action
        # action_indices = torch.Tensor(action_indices).long().to(self.device)

        # Decide whether to keep selected actions or performing random ones
        random_action_indices = torch.Tensor([torch.randint(0, len(actions[b]), (1,)) 
                                for b in range(batch_size)]).long().to(self.device)  # Make it an int tensor
        rand_choice = torch.rand((batch_size,), device=self.device)
        less_than_epsilon = rand_choice < self.epsilon
        chosen_idx = less_than_epsilon * random_action_indices + (~less_than_epsilon)*action_indices

        action = [actions[b][chosen_idx[b]] if len(actions[b]) > 0 else "" for b in range(batch_size)]  

        # Score again to get final q values for the final commands and to update state_hidden
        q, state_hidden = self.scorer(input_states, action)
        self.scorer.state_hidden = state_hidden

        # # Paraphrasing training, if any.
        # if self.paraphraser is not None:
        #     self.paraphrase_training(state, action, self.paraphraser, mode, episode_no)

        return action, state, actions, q


    def get_state_vectors(self, obs: str, action: str) -> torch.Tensor:
        """
        Retrieves the state represention for the given input.

        Args:
            obs(str) : Observation
            info(Mapping) : Information dict.
        
        Returns:
            s(torch.Tensor) : The state representation
        """

        with torch.no_grad():
            q_values, state_hidden = self.scorer(list(obs), action)

        return state_hidden


class KnowledgeAwareAgent:
    """ Knowledgeable Neural Agent for playing TextWorld games. """
    UPDATE_FREQUENCY = 20
    LOG_FREQUENCY = 20 # in episodes
    GAMMA = 0.9
    type = "KnowledgeAware"

    def __init__(self, graph, opt, tokenizer=None, rel_extractor = None, device=None) -> None:
        print("Initializing Knowledge-Aware Neural Agent")
        self.seed = opt.seed
        self.hidden_size=opt.hidden_size
        self.device = device
        self.graph_only = opt.graph_only
        self.local_evolve_type = opt.local_evolve_type  # self or ground
        self.world_evolve_type = opt.world_evolve_type  # self or khop or khop+prune or manual
        self._initialized = False
        self._epsiode_has_started = False
        self.sentinel_node = True # Sentinel node is added to local/world to allow attention module
        self.epsilon = opt.egreedy_epsilon
        self.tokenizer = tokenizer
        self.rel_extractor = rel_extractor
        self.action_score_type = opt.action_score_type
        self.attention_type = opt.attention_type
        self.pruned_concepts = []

        self.emb_loc = opt.emb_loc
        self.word_emb_type = opt.word_emb_type
        self.graph_emb_type = opt.graph_emb_type
        self.word_emb, self.graph_emb = None, None
        self.word2id, self.node2id = {}, {}

        self._episode_has_started = False

        if self.word_emb_type is not None and opt.agent_type != 'oracle':
            if self.word_emb_type == 'bert':
                # Max sequence len is 512 in BERT
                self.lm_tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
                self.lm_tokenizer.bos_token = ''
                self.lm_tokenizer.eos_token = ''
                self.word2id["<PAD>"] = self.lm_tokenizer.pad_token_id
                self.word_emb = self.word_emb_type
            elif self.word_emb_type == 'gpt2':
                self.lm_tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
                # Add the pad token to tokenizer dictionary.
                # len(tokenizer) = vocab_size + 1
                self.lm_tokenizer.add_special_tokens({"additional_special_tokens": ["<PAD>"]})
                self.lm_tokenizer.pad_token = "<PAD>"
                # We need to resize the embedding layer because we added the pad token.
                # self.lm_tokenizer.resize_token_embeddings(len(self.lm_tokenizer))
                self.word2id["<PAD>"] = self.lm_tokenizer.pad_token_id
                self.word_emb = self.word_emb_type
            else:
                self.word_emb = load_embeddings(self.emb_loc, self.word_emb_type)
                self.word_vocab = self.word_emb.vocab
                for i, w in enumerate(self.word_vocab):
                    self.word2id[w] = i
        # Graphs
        self.graph_type = opt.graph_type
        self.comb_type = opt.comb_type
        self.reset_graph()

        if self.graph_emb_type is not None and (
                'local' in self.graph_type or 'world' in self.graph_type) and opt.agent_type != 'oracle':
            self.graph_emb = load_embeddings(self.emb_loc, self.graph_emb_type)
            self.kg_graph = graph
            self.node_vocab = self.graph_emb.vocab
            if self.word_emb_type == self.graph_emb_type:
                self.node2id = self.word2id
            else:
                for i, w in enumerate(self.node_vocab):
                    self.node2id[w] = i
        if "lm" in opt.agent_type:
            self.epsilon = 0.3
            if "gpt2" in opt.agent_type:
                self.lm_tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
                # Add the pad token to tokenizer dictionary.
                # len(tokenizer) = vocab_size + 1
                self.lm_tokenizer.add_special_tokens({"additional_special_tokens": ["<PAD>"]})
                self.lm_tokenizer.pad_token = "<PAD>"
                # We need to resize the embedding layer because we added the pad token. - Doing this in the scorer
                # self.lm_tokenizer.resize_token_embeddings(len(self.lm_tokenizer))
                self.model = scorer.LMCommandScorer(self.lm_tokenizer, device)
            elif "bert" in opt.agent_type:
                # Max sequence len is 512 in BERT
                self.lm_tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
                self.model = scorer.LMCommandScorer(self.lm_tokenizer, device, lm_type="bert")
                self.lm_tokenizer.bos_token = ''
                self.lm_tokenizer.eos_token = ''
        elif opt.agent_type == 'oracle':
            self.objs, self.containers, self.objs_con_map = defaultdict(lambda: None), defaultdict(
                lambda: None), defaultdict(lambda: None)
            self.inventory_entities = defaultdict(lambda: None)
            self.model = scorer.OracleCommandScorer()
        else:
            print("=== KG")
            self.model = scorer.CommandScorerWithKG(self.word_emb, self.graph_emb, self.graph_type, self.comb_type, self.graph_only,
                                                    self.action_score_type, hidden_size=self.hidden_size,
                                                    attention_type=opt.attention_type,dropout_ratio=opt.dropout_ratio, device=device)
            self.optimizer = optim.Adam(self.model.parameters(), 0.00003) # 0.00003

        if torch.cuda.is_available():
            # self.model.cuda()
            self.model.to(device)

        self.hist_scmds_size = opt.hist_scmds_size
        self.stats = {"episode": defaultdict(list), "game": defaultdict(list)}
        self.mode = "test"

    def start_episode(self, batch_size):
        # Called at the beginning of each episode
        self._episode_has_started = True
        if self.mode == 'train':
            self.no_train_episodes += 1
            self.transitions = [[] for _ in range(batch_size)]
            self.stats["game"] = defaultdict(list)
        self.reset_parameters(batch_size)

    def end_episode(self):
        # Called at the end of each episode
        self._episode_has_started = False
        self.reset_graph()

        if self.mode == 'train':
            for k, v in self.stats["game"].items():
                self.stats["episode"][k].append(np.mean(v, axis=0))
            if self.no_train_episodes % self.LOG_FREQUENCY == 0:
                msg = "{}. ".format(self.no_train_episodes)
                msg += "  " + "  ".join("{}: {:5.2f}".format(k, np.mean(v,axis=0)) for k, v in self.stats["episode"].items())
                print(msg)
                self.stats["episode"] = defaultdict(list) # reset stat

    def train(self, batch_size=1):
        self.mode = "train"
        self.model.train()
        self.no_train_step = 0
        self.no_train_episodes = 0

    def test(self,batch_size=1):
        self.mode = "test"
        self.model.eval()
        self.model.reset_hidden(batch_size)

    def reset_parameters(self, batch_size):
        # Called at the beginning of each batch
        self.agent_loc = ['' for _ in range(batch_size)]
        self.last_done = [False] * batch_size
        if self.mode == 'train':
            self.last_score = tuple([0.0] * batch_size)
            self.batch_stats = [{"max": defaultdict(list), "mean": defaultdict(list)} for _ in range(batch_size)]
        self.model.reset_hidden(batch_size)
        self.reset_graph()
        if self.type == 'oracle':
            self.objs, self.containers, self.objs_con_map = defaultdict(lambda: None), defaultdict(
                lambda: None), defaultdict(lambda: None)
            self.inventory_entities = defaultdict(lambda: None)

    def reset_graph(self):
        # Todo: Do not forget World Knowledge graph across games??
        #  Keep one KG for all games
        self.world_graph = {}
        self.local_graph = {}
        self.rel_extractor.agent_loc = ''
        self.current_facts = defaultdict(set)  # unserialized facts, use serialize_facts() from utils

    @property
    def infos_to_request(self) -> EnvInfos:
        return EnvInfos(description=True, inventory=True, admissible_commands=True,won=True, lost=True,location = True,
                        last_action=True,game=True,facts=True,entities=True) # Last line needed for ground truth local graph

    def get_local_graph(self, obs, hint, infos, cmd, prev_facts, graph_mode,prune_nodes):
        if graph_mode == "full":
            current_facts = process_full_facts(infos["game"], infos["facts"])
            current_triplets = serialize_facts(current_facts)  # planning graph triplets
            local_graph, entities = construct_graph(current_triplets)
        else:
            if self.local_evolve_type == 'self': # Similar to KG-DQN
                # Build agent's observation: feedback + look + inventory.
                if infos["description"] in obs:
                    state = "{}\n{}\n{}".format(obs, infos["inventory"]," ".join(hint))
                else:
                    state = "{}\n{}\n{}\n".format(obs, infos["description"], infos["inventory"]," ".join(hint))
                prev_action = cmd
                if cmd == 'restart':
                    prev_action = None
                local_graph, current_facts = self.rel_extractor.fetch_triplets(state, infos["local_graph"], prev_action=prev_action)
                entities = self.rel_extractor.kg_vocab
            else: # Ground-Truth, from textworld
                current_facts = process_step_facts(prev_facts, infos["game"], infos["facts"],
                                                    infos["last_action"], cmd)
                current_triplets = serialize_facts(current_facts)  # planning graph triplets
                local_graph, entities = construct_graph(current_triplets)
        return local_graph, current_facts, entities

    def get_world_graph(self, obs, hint, infos, graph_mode,prune_nodes):
        # hints could be list of goals or recipe to follow.
        # Options to choose for evolve graph: self, khop neighbours (with/ without pruning), manual
        add_edges = []
        if graph_mode == "full":
            if 'goal_graph' in infos and infos['goal_graph']:
                add_edges = [[e.replace('_', ' ') for e in edge]+["AtLocation"] for edge in infos['goal_graph'].edges]

            entities = []
            prev_entities = infos["entities"]
            inventory_entities = self.tokenizer.extract_world_graph_entities(infos["inventory"], self.kg_graph)
            for entity in prev_entities:
                et_arr = re.split(r'[- ]+', entity)
                entity_nodes = any_substring_extraction(entity, self.kg_graph, ngram=len(et_arr))
                jentity = '_'.join(et_arr)

                if not entity_nodes: # No valid entry in the kg_graph
                    entity_nodes = set(jentity)
                for en in entity_nodes:
                    if en != jentity:
                        add_edges.append([en, jentity, "RelatedTo"])
                # if jentity in entity_nodes and len(entity_nodes) == 1 and len(self.kg_graph[jentity]) < 3:  # case king-size bed, very few links
                #     entity_nodes = any_substring_extraction(entity, self.kg_graph, ngram=len(et_arr))
                #     for en in entity_nodes:
                #         if en != jentity:
                #             add_edges.append([en, jentity, "partOf"])
                entities.extend(entity_nodes)
            graph = shortest_path_subgraph(self.kg_graph, nx.DiGraph(), entities)
            world_graph, entities = add_triplets_to_graph(graph, add_edges)
        else:
            prev_entities = list(infos["world_graph"].nodes) if infos["world_graph"] else []
            state = "{}\n{}".format(obs, infos["description"])
            hint_str = " ".join(hint)
            state_entities = self.tokenizer.extract_world_graph_entities(state, self.kg_graph)
            hint_entities = self.tokenizer.extract_world_graph_entities(hint_str, self.kg_graph)
            inventory_entities = self.tokenizer.extract_world_graph_entities(infos["inventory"], self.kg_graph)
            # extract_entity(text, vocabulary, noun_only_tokens=None, stopwords=None)
            new_entities = list((state_entities | hint_entities | inventory_entities ) - set(prev_entities + self.tokenizer.ignore_list + self.pruned_concepts))
            world_graph = infos["world_graph"]
            node_weights = {}
            if not nx.is_empty(world_graph):
                node_weights = nx.get_node_attributes(world_graph, 'weight')
                # sentinel_weight = world_graph.graph['sentinel_weight']


            # with open('sample_medium1_state_texts.txt', 'a') as fout:
            #     state_full = "{} *** {} *** {} *** {}".format(obs, infos["description"],infos["inventory"],hint_str)
            #     line = state_full.replace('\n', '')
            #     line = line.replace('\t', '')
            #     fout.write(line + '\n')
            # with open('sample_medium1_concepts.txt', 'a') as fout:
            #     fout.write(','.join(new_entities) + '\n')
            if self.world_evolve_type == 'self':
                entities = prev_entities + new_entities
                world_graph = self.kg_graph.subgraph(entities).copy()
            elif 'khop' in self.world_evolve_type:
                if new_entities:
                    # Setting max_khop_degree to higher value results in adding high-degree nodes ==> noise
                    # cutoff =1 select paths of length 2 between every pair of nodes.
                    new_graph = khop_neighbor_graph(self.kg_graph, new_entities, cutoff=1,max_khop_degree=20)
                    world_graph = nx.compose(world_graph, new_graph)
            elif self.world_evolve_type == 'manual':
                assert ('manual_world_graph' in infos and infos['manual_world_graph'] and 'graph' in infos[
                    'manual_world_graph']), 'No valid manual world graph found. Use other options'
                select_entities = list(set(infos['manual_world_graph']['entities']).intersection(set(new_entities)))
                new_graph = khop_neighbor_graph(infos['manual_world_graph']['graph'], select_entities, cutoff=1)
                world_graph = nx.compose(world_graph, new_graph)
            else: # self more options = self_plus
                if new_entities or inventory_entities:
                    command_entities=[]
                    for cmd in infos['admissible_commands']:
                        if 'put' in cmd or 'insert' in cmd:
                            entities = self.tokenizer.extract_world_graph_entities(cmd, self.kg_graph)
                            command_entities.extend(entities)
                    command_entities = list(set(command_entities))
                        # cmd_tokens = cmd.split(' ')
                        # obj = []
                        # if cmd_tokens[0] == 'put' or cmd_tokens[0] == 'insert':
                        #     set_id = 'object'
                        #     for i in range(1,len(cmd_tokens)):
                        #         if cmd_tokens[i] == 'on':
                        #             entities[set_id].append(' '.join(obj))
                        #             set_id = 'container'
                        #             obj = []
                        #         else:
                        #             obj.append(cmd_tokens[i])
                        #     if obj:
                        #         entities[set_id].append(' '.join(obj))
                    world_graph = shortest_path_subgraph(self.kg_graph, world_graph,new_entities,inventory_entities,command_entities)

            if prune_nodes and not nx.is_empty(world_graph) and len(
                    world_graph.nodes) > 10:
                prune_count = int(len(world_graph.nodes) / 20)
                for _ in range(prune_count):
                    if any(node_weights):
                        rnode = min(node_weights, key=node_weights.get)
                        self.pruned_concepts.append(rnode)
                        # print('pruning ' + rnode)
                        world_graph.graph['sentinel_weight'] += node_weights[rnode]
                        if rnode in world_graph:
                            world_graph.remove_node(rnode)

            world_graph.remove_edges_from(nx.selfloop_edges(world_graph))
            entities = list(world_graph.nodes)
        return world_graph, entities

    def update_current_graph(self, obs, cmd, hints, infos, graph_mode,prune_nodes=False):
        # hints could be list of goals or recipe to follow.

        batch_size = len(obs)
        info_per_batch = [{k: v[i] for k, v in infos.items()} for i in range(len(obs))]
        for b in range(batch_size):

            if 'local' in self.graph_type:
                self.rel_extractor.agent_loc=self.agent_loc[b]
                info_per_batch[b]["local_graph"] = self.local_graph[b] if b in self.local_graph else nx.DiGraph()
                local_graph, current_facts, _ = self.get_local_graph(obs[b], hints[b],info_per_batch[b], cmd[b], self.current_facts[b],graph_mode, prune_nodes)
                self.agent_loc[b] = self.rel_extractor.agent_loc
                self.local_graph[b] = local_graph
                self.current_facts[b] = current_facts

            if 'world' in self.graph_type:
                info_per_batch[b]["world_graph"] = self.world_graph[b] if b in self.world_graph else nx.DiGraph()
                # info_per_batch[b]["goal_graph"] = infos["goal_graph"][b] if 'goal_graph' in infos else None
                world_graph, _ = self.get_world_graph(obs[b], hints[b], info_per_batch[b], graph_mode, prune_nodes)

                self.world_graph[b] = world_graph

    def _process(self, texts, vocabulary, sentinel = False):
        # texts = list(map(self.extract_entity_ids, texts))
        # chheck vocabulary size to differentiate between bert vs glove/numberbatch type embeddings
        if len(vocabulary)==1 and (self.word_emb_type == 'bert' or self.word_emb_type == 'gpt2'):
            return self._process_lm(
                [(self.lm_tokenizer.bos_token + ' ' + texts[b] + " " + self.lm_tokenizer.eos_token)
                 for b in range(len(texts))], sentinel)
        else:
            PAD_ID = vocabulary["<PAD>"] if "<PAD>" in vocabulary else 0
            texts = [self.tokenizer.extract_entity_ids(word, vocabulary) for word in texts]
            num_items = len(texts) + 1 if sentinel else len(texts)  # Add sentinel entry here for the attention mechanism
            max_len = max(len(l) if l else 1 for l in texts) if texts else 1
            return  pad_listoflists(texts, num_items,max_len,self.device,PAD_ID)

    def _process_lm(self, texts, sentinel = False):
        PAD_ID = self.lm_tokenizer.pad_token_id
        tokens = [self.lm_tokenizer.encode(
                    self.tokenizer._preprocess(word), add_special_tokens=True, truncation=True, max_length = self.lm_tokenizer.model_max_length)  for word in texts]
        num_items = len(tokens) + 1 if sentinel else len(tokens)  # Add sentinel entry here for the attention mechanism
        max_len = max(len(l) if l else 1 for l in tokens) if tokens else 1
        return pad_listoflists(tokens, num_items,max_len,self.device,PAD_ID)

    def _discount_rewards(self, batch_id, last_values):
        returns, advantages = [], []
        R = last_values.data
        for t in reversed(range(len(self.transitions[batch_id]))):
            rewards, _, _, _, values,_ = self.transitions[batch_id][t]
            R = torch.tensor(rewards) + self.GAMMA * R
            adv = R - values
            returns.append(R)
            advantages.append(adv)

        return returns[::-1], advantages[::-1]

    def state_action_pairs(self,obs,infos, scored_commands):
        batch_size = len(obs)
        # Build agent's observation: feedback + look + inventory.
        if infos["description"][0] in obs[0]:
            state = ["{}\n{} {}".format(obs[b], infos["inventory"][b], ' \n'.join(
                scored_commands[b])) for b in range(batch_size)]
        else:
            state = ["{}\n{}\n{} {}".format(obs[b], infos["description"][b], infos["inventory"][b], ' \n'.join(
            scored_commands[b])) for b in range(batch_size)]
        actions = infos["admissible_commands"]
        return state, actions

    def act(self, obs: str, score: int, done: bool, infos: Mapping[str, Any], scored_commands: list, action_sel_type =None):
        batch_size = len(obs)
        state, actions = self.state_action_pairs(obs, infos, scored_commands)
        state_full = "{} *** {} *** {}".format(obs, infos["description"], infos["inventory"])
        line = state_full.replace('\n', '')
        line = line.replace('\t', '')
        # print(line)

        if not self._episode_has_started:
            self.start_episode(batch_size)

        just_finished = [done[b] != self.last_done[b] for b in range(batch_size)]
        sel_rand_action_idx = [np.random.choice(len(actions[b])) for b in range(batch_size)]
        if action_sel_type == 'random':
            return [actions[b][sel_rand_action_idx[b]] for b in range(batch_size)]
        if action_sel_type == 'oracle':
            dir_entities = ['north', 'south', 'east', 'west']
            sel_oracle_action_idx = []
            for b in range(batch_size):
                sel_oracle_action_idx.append(-1)
                all_entities = list(set(infos["entities"][b]).difference(dir_entities))
                if not self.objs_con_map[b]:
                    self.objs[b], self.containers[b], self.objs_con_map[b] = {}, {}, {}
                    self.inventory_entities[b]={}
                    assert ('manual_world_graph' in infos and infos['manual_world_graph'][b] and 'triplets' in infos[
                    'manual_world_graph'][b]), 'No valid manual world graph found. Use other options'
                    # Fill self.inventory_entries with initial inventory here
                    taken_entities = infos["inventory"][b].split('\n')[1:]
                    for ent in taken_entities:
                        self.inventory_entities[b][ent.strip()] = 1
                    for (o, c, r) in infos['manual_world_graph'][b]['triplets']:
                        # o, c = o.replace("_", " "), c.replace("_", " ")
                        self.objs[b][o] = 0
                        self.containers[b][c] = ''
                        if o in self.objs_con_map[b]:
                            self.objs_con_map[b][o].append(c)
                        else:
                            self.objs_con_map[b][o]=[c]

                inventory_entities = []
                taken_entities = infos["inventory"][b].split('\n')[1:]
                for ent in taken_entities:
                    # ent_match_set = self.tokenizer.extract_world_graph_entities(ent.strip(), self.objs_con_map[b])
                    ent_match_set =  self.tokenizer.extractor(ent.strip(), self.objs_con_map[b])
                    if len(ent_match_set)==1:
                        inventory_entities.extend(list(ent_match_set))
                    elif len(ent_match_set) > 1:
                        inventory_entities.extend(list(ent_match_set))
                    else:
                        print('No match') # No match

                take_state = False
                put_state = False

                # Took all the possible objects from this room
                # Double check here:
                for idx, action in enumerate(actions[b]):
                    if 'take' in action:
                        sub_id = action.find(' from')
                        sel_entity = action[5:].strip()
                        if sub_id >0:
                            sel_entity = action[5:sub_id+1].strip()
                        match_found = False
                        for seen_entity in self.inventory_entities[b]:
                            if sel_entity in seen_entity:
                                match_found = True
                        if match_found:
                            continue
                        sel_oracle_action_idx[b] = idx
                        self.inventory_entities[b][sel_entity] = 0
                        take_state = True
                        break

                if not take_state:
                    for idx, action in enumerate(actions[b]):
                        if not ('put' in action or 'insert' in action):
                            continue
                        if put_state:
                            break
                        if 'put' in action:
                            end_id = action.find(' on')
                            obj_str = action[:end_id + 1]
                            cont_str = action[end_id + 3:]
                        else:
                            end_id = action.find(' into')
                            obj_str = action[:end_id + 1]
                            cont_str = action[end_id + 5:]

                        for obj in inventory_entities:
                            if obj in self.objs_con_map[b]:
                                containers = self.objs_con_map[b][obj]
                                obj = obj.replace("_", " ")
                                for cntr in containers:
                                    cntr = cntr.replace("_", " ")
                                    if obj in obj_str  and cntr in cont_str:
                                        sel_oracle_action_idx[b] = idx
                                        put_state = True
                                        break
                    if not put_state:
                        if sel_oracle_action_idx[b] < 0:
                            if done[b]:
                                for idx, action in enumerate(actions[b]):
                                    if action == 'look':
                                        sel_oracle_action_idx[b] = idx
                                        break
                            else:
                                print('ERROR') # Go to the other room
                    # for obj in inventory_entities:
                    #     if self.objs[b][obj] == 1 and obj in self.objs_con_map[b]:
                    #         cntr =  self.objs_con_map[b][obj]
                    #         put_entities = [obj, cntr]
                    #         break
                    # if put_entities:
                    #     used_act_type = self.containers[b][put_entities[1]]
                    #     for idx, action in enumerate(actions[b]):
                    #         if used_act_type != 'insert' and 'insert' in action and put_entities[0] in action and put_entities[1] in action:
                    #             sel_oracle_action_idx[b] = idx
                    #             self.containers[b][put_entities[1]] = 'insert'
                    #             break
                    #         elif used_act_type != 'put' and 'put' in action and put_entities[0] in action and put_entities[1] in action:
                    #             sel_oracle_action_idx[b] = idx
                    #             self.containers[b][put_entities[1]] = 'put'
                    #             break
                    # else:
                    #     if sel_oracle_action_idx[b] < 0:
                    #         if done[b]:
                    #             for idx, action in enumerate(actions[b]):
                    #                 if action == 'look':
                    #                     sel_oracle_action_idx[b] = idx
                    #                     break
                    #         else:
                    #             print('ERROR')

            return [actions[b][sel_oracle_action_idx[b]] for b in range(batch_size)]

        if action_sel_type == 'lm':
            # input_ids = []
            # for b in range(batch_size):
            #     input_ids.append(self.lm_tokenizer.encode(
            #         self.tokenizer._preprocess("{}\n{}\n{}".format(obs[b], infos["description"][b], infos["inventory"][b])),
            #         add_special_tokens=True))
            # num_items = len(input_ids)
            # max_lens = max(len(l) if input_ids else 1 for l in input_ids)
            # padded = np.ones((num_items, max_len)) *
            # state_ids = torch.cat(input_ids, dim=0)
            # input_ids = []
            # for b in range(batch_size):
            #     input_ids.append(torch.tensor([self.lm_tokenizer.encode(
            #         self.tokenizer._preprocess(
            #             "{}\n{}\n{}".format(obs[b], infos["description"][b], infos["inventory"][b])),
            #         add_special_tokens=True)]))
            # state_ids = torch.cat(input_ids, dim=0)
            state_tensor, state_mask = self._process_lm(
                [(self.lm_tokenizer.bos_token + ' ' + state[b] + " " + self.lm_tokenizer.eos_token)
                 for b in range(batch_size)])

            command_list = []
            for b in range(batch_size):
                cmd_b, _ =self._process_lm(actions[b])
                command_list.append(cmd_b)
            max_num_candidate = max_len(actions)
            max_num_word = max([cmd.size(1) for cmd in command_list])
            commands_tensor, commands_mask = pad_batch_listoftensors(command_list, batch_size,max_num_candidate,max_num_word,self.device,PAD_ID= self.lm_tokenizer.pad_token_id)

            outputs, indexes = self.model(state_tensor, state_mask, commands_tensor, commands_mask)
            sel_action_idx = [indexes[b] for b in range(batch_size)]
            action = [actions[b][sel_action_idx[b]] for b in range(batch_size)]
            new_action = []
            for b,cmd in enumerate(action):
                self.epsilon = 0.75
                rand_num = torch.rand((1,), device=self.device)  # np.random.uniform(low=0.0, high=1.0, size=(1,))
                less_than_epsilon = (rand_num < self.epsilon).long()  # batch
                greater_than_epsilon = 1 - less_than_epsilon
                choosen_idx = less_than_epsilon * sel_rand_action_idx[b] + greater_than_epsilon * sel_action_idx[b]
                new_action.append(actions[b][choosen_idx])
            action = new_action
            return action

        torch.autograd.set_detect_anomaly(True)
        input_t = []

        # Tokenize and pad the input and the commands to chose from.
        state_tensor, state_mask = self._process(state, self.word2id)

        command_list = []
        for b in range(batch_size):
            cmd_b, cmd_mask = self._process(actions[b],self.word2id)
            command_list.append(cmd_b)
        max_num_candidate = max_len(actions)
        max_num_word = max([cmd.size(1) for cmd in command_list])
        commands_tensor, commands_mask = pad_batch_listoftensors(command_list, batch_size, max_num_candidate, max_num_word,
                                                self.device,PAD_ID = self.word2id["<PAD>"] if "<PAD>" in self.word2id else 0)
        # commands_tensor = to_tensor(np.zeros((batch_size, max_num_candidate, max_num_word)), self.device)
        # for b in range(batch_size):
        #     commands_tensor[b,:command_list[b].size(0), :command_list[b].size(1)] = command_list[b]

        localkg_tensor = torch.FloatTensor()
        localkg_adj_tensor = torch.FloatTensor()
        worldkg_tensor = torch.FloatTensor()
        worldkg_adj_tensor = torch.FloatTensor()
        localkg_hint_tensor = torch.FloatTensor()
        worldkg_hint_tensor = torch.FloatTensor()

        # Merge local and world graphs and treat them as one graph
        world_graph_copy = {}
        local_graph_copy = {}
        if self.comb_type == 'merge' and self.graph_emb_type is not None and 'world' in self.graph_type and 'local' in self.graph_type:
            world_graph_copy = self.world_graph.copy()
            local_graph_copy = self.local_graph.copy()
            current_graphs = {}
            for b in range(batch_size):
                # current_graphs[b], current_entities = add_triplets_to_graph(self.local_graph[b].copy(),
                #                                                         [[e.replace('_', ' ') for e in edge if e is not None]
                #                                                          for edge in
                #                                                          self.world_graph[b].edges.data('relation')])
                current_graphs[b] = nx.compose(self.world_graph[b], self.local_graph[b])
            self.world_graph = current_graphs
            self.local_graph = current_graphs
            del current_graphs
        if self.graph_emb_type is not None and ('local' in self.graph_type or 'world' in self.graph_type):
            # prepare Local graph and world graph ....
            # Extra empty node (sentinel node) for no attention option
            #  (Xiong et al ICLR 2017 and https://arxiv.org/pdf/1612.01887.pdf)

            if 'world' in self.graph_type:
                world_entities = []
                for b in range(batch_size):
                    # if self.graph_type == 'local+world':
                    #     current_graph, current_entities = add_triplets_to_graph(self.local_graph[b].copy(),
                    #                                                                   [[e.replace('_', ' ') for e in edge] for edge in
                    #                                                                    self.world_graph[b].edges.data('relation')])
                    # elif self.graph_type == "local":
                    #     current_graph, current_entities = self.local_graph[b], self.local_graph[b].nodes()
                    # elif self.graph_type == "world":
                    #     current_graph, current_entities = self.world_graph[b], self.world_graph[b].nodes()
                    # else:
                    #     print("unknown graph type ...")
                    world_entities.extend(self.world_graph[b].nodes())
                world_entities = set(world_entities)
                wentities2id = dict(zip(world_entities,range(len(world_entities))))
                max_num_nodes = len(wentities2id) + 1 if self.sentinel_node else len(wentities2id)
                worldkg_tensor, worldkg_mask = self._process(list(wentities2id.keys()), self.node2id, sentinel = self.sentinel_node)
                world_adj_matrix = np.zeros((batch_size, max_num_nodes, max_num_nodes), dtype="float32")
                for b in range(batch_size):
                    # get adjacentry matrix for each batch based on the all_entities
                    triplets = [list(edges) for edges in self.world_graph[b].edges.data('relation')]
                    for [e1, e2, r] in triplets:
                        e1 = wentities2id[e1]
                        e2 = wentities2id[e2]
                        world_adj_matrix[b][e1][e2] = 1.0
                        world_adj_matrix[b][e2][e1] = 1.0 # reverse relation
                    # kg_adj_matrix[b] = nx.to_numpy_matrix(self.current_graph)
                    # np.fill_diagonal(kg_adj_matrix[b], 1.0)
                    for e1 in list(self.world_graph[b].nodes):
                        e1 = wentities2id[e1]
                        world_adj_matrix[b][e1][e1] = 1.0
                    if self.sentinel_node: # Fully connected sentinel
                        world_adj_matrix[b][-1,:] = np.ones((max_num_nodes),dtype="float32")
                        world_adj_matrix[b][:,-1] = np.ones((max_num_nodes), dtype="float32")
                worldkg_adj_tensor = to_tensor(world_adj_matrix, self.device, type="float")

            if 'local' in self.graph_type:
                local_entities = []
                for b in range(batch_size):
                    local_entities.extend(self.local_graph[b].nodes())
                local_entities = set(local_entities)
                lentities2id = dict(zip(local_entities,range(len(local_entities))))
                max_num_nodes = len(lentities2id) + 1 if self.sentinel_node else len(lentities2id)
                localkg_tensor, localkg_mask = self._process(list(lentities2id.keys()), self.word2id, sentinel = self.sentinel_node)
                local_adj_matrix = np.zeros((batch_size, max_num_nodes, max_num_nodes), dtype="float32")
                for b in range(batch_size):
                    # get adjacentry matrix for each batch based on the all_entities
                    triplets = [list(edges) for edges in self.local_graph[b].edges.data('relation')]
                    for [e1, e2, r] in triplets:
                        e1 = lentities2id[e1]
                        e2 = lentities2id[e2]
                        local_adj_matrix[b][e1][e2] = 1.0
                        local_adj_matrix[b][e2][e1] = 1.0
                    for e1 in list(self.local_graph[b].nodes):
                        e1 = lentities2id[e1]
                        local_adj_matrix[b][e1][e1] = 1.0
                    if self.sentinel_node:
                        local_adj_matrix[b][-1,:] = np.ones((max_num_nodes),dtype="float32")
                        local_adj_matrix[b][:,-1] = np.ones((max_num_nodes), dtype="float32")
                localkg_adj_tensor = to_tensor(local_adj_matrix, self.device, type="float")

            if len(scored_commands) > 0:
                # Get the scored commands as one string
                hint_str = [' \n'.join(
                        scored_commands[b][-self.hist_scmds_size:]) for b in range(batch_size)]
            else:
                hint_str = [obs[b] + ' \n' + infos["inventory"][b] for b in range(batch_size)]
            localkg_hint_tensor, localkg_hint_mask = self._process(hint_str, self.word2id)
            worldkg_hint_tensor, worldkg_hint_mask = self._process(hint_str, self.node2id)
            # command_list = []
            # for b in range(batch_size):
            #     if 'world' in self.graph_type:
            #         cmd_b = self._process(actions[b], self.node2id)
            #     else:
            #         cmd_b = self._process(actions[b], self.word2id)
            #     command_list.append(cmd_b)
            # max_num_candidate = max_len(actions)
            # max_num_word = max([cmd.size(1) for cmd in command_list])
            # kg_cmd_tensor = to_tensor(np.zeros((batch_size, max_num_candidate, max_num_word)), self.device)
            # for b in range(batch_size):
            #     kg_cmd_tensor[b, :command_list[b].size(0), :command_list[b].size(1)] = command_list[b]
        # if self.emb_types[2] is not None:
        #     kg_commands_tensor = self._process(actions,self.node2id)
        #
        # scored_commands_tensor = torch.FloatTensor()
        # kg_scored_commands_tensor = torch.FloatTensor()
        # if len(scored_commands) > 0:
        #     # Get the scored commands as one string
        #     sc_str = ' \n'.join(scored_commands[-self.hist_scmds_size:])
        #     if self.emb_types[1] is not None:
        #         self.vocabulary = self.vocabs[1]
        #         scored_commands_tensor = self._process([sc_str])
        #     if self.emb_types[3] is not None:
        #         self.vocabulary = self.vocabs[3]  # Use the vocabulary specific to KG embeddings
        #         kg_scored_commands_tensor = self._process([sc_str])
        #     self.vocabulary = self.vocabs[0]
        #
        # input_tensor.append(state_tensor)
        # input_tensor.append(commands_tensor)
        # input_tensor.append(scored_commands_tensor)
        # input_tensor.append(kg_commands_tensor)
        # input_tensor.append(kg_scored_commands_tensor)
        # Get our next action and value prediction.
        input_t.append(state_tensor)
        input_t.append(commands_tensor)
        input_t.append(commands_mask)
        input_t.append(localkg_tensor)
        input_t.append(localkg_hint_tensor)
        input_t.append(localkg_adj_tensor)
        input_t.append(worldkg_tensor)
        input_t.append(worldkg_hint_tensor)
        input_t.append(worldkg_adj_tensor)

        outputs, probs, indexes, values = self.model(*input_t)
        outputs, probs, indexes, values = outputs, probs, indexes.view(batch_size), values.view(batch_size)
        sel_action_idx = [indexes[b] for b in range(batch_size)]
        action = [actions[b][sel_action_idx[b]] for b in range(batch_size)]

        if any(done):
            for b in range(batch_size):
                if done[b]:
                    self.model.reset_hidden_per_batch(b)
                    action[b] = 'look'

        if self.mode == "test":
            self.last_done = done
            return action

        self.no_train_step += 1
        batch_loss = 0.0
        last_score = list(self.last_score)
        for b, score_b in enumerate(score):
            # Update local/world graph attention weights
            if 'world' in self.graph_type:
                with torch.no_grad():
                    att_wts = self.model.world_attention[b].flatten().cpu().numpy()
                edge_attr = dict(zip(wentities2id.keys(),att_wts))
                nx.set_node_attributes(self.world_graph[b], edge_attr, 'weight')
                # pos = nx.spring_layout(self.world_graph[0], k=0.95)
                # weights = []
                # for node in self.world_graph[0].nodes:
                #     weights.append(edge_attr[node])
                # cmap = plt.cm.RdPu
                # vmin = np.min(weights)
                # vmax = np.max(weights)
                # nx.draw(self.world_graph[b], pos, edge_color='black', width=1, linewidths=1, node_size=1000,
                #         node_color=weights, vmin=vmin, vmax=vmax, cmap=cmap,
                #         node_shape='o', alpha=0.9, font_size=8, with_labels=True, label='Attention')
                # sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(vmin=vmin, vmax=vmax))
                # sm._A = []
                # plt.colorbar(sm)
                # plt.show()
                self.world_graph[b].graph["sentinel_weight"] = att_wts[-1]
            if 'local' in self.graph_type and self.comb_type != 'merge':
                with torch.no_grad():
                    att_wts = self.model.local_attention[b].flatten().cpu().numpy()
                edge_attr = dict(zip(lentities2id.keys(),att_wts))
                nx.set_node_attributes(self.local_graph[b], edge_attr, 'weight')
                self.local_graph[b].graph["sentinel_weight"] = att_wts[-1]
            if 'world' in self.graph_type and 'local' in self.graph_type and self.comb_type == 'coattn':
                with torch.no_grad():
                    coatt_wts = self.model.coatt_scores[b].squeeze().cpu().data.numpy()
            if self.transitions[b]:
                reward = (score_b - last_score[b])
                reward = reward + 100 if infos["won"][b] else reward
                reward = reward - 100 if infos["lost"][b] else reward
                self.transitions[b][-1][0] = reward  # Update reward information.
                last_score[b] = score_b
            if self.no_train_step % self.UPDATE_FREQUENCY == 0 or just_finished[b]:
                # Update model
                returns, advantages = self._discount_rewards(b, values[b])
                for transition, ret, advantage in zip(self.transitions[b], returns, advantages):
                    reward, indexes_, outputs_, probs_, values_, done_ = transition
                    if done_:
                        continue
                    advantage = advantage.detach()  # Block gradients flow here.
                    log_probs = torch.log(probs_)
                    log_probs[torch.isinf(log_probs)] = 0.0
                    log_action_probs = log_probs[indexes_]
                    # log_action_probs = log_probs.gather(1, indexes_.view(batch_size, 1))
                    policy_loss = -log_action_probs * advantage
                    value_loss = (.5 * (values_ - ret) ** 2.)
                    entropy = (-probs_ * log_probs).sum()
                    entropy[torch.isnan(entropy)] = 0.0
                    batch_loss += policy_loss + 0.5 * value_loss - 0.0001 * entropy

                    self.batch_stats[b]["mean"]["reward"].append(reward)
                    self.batch_stats[b]["mean"]["policy"].append(policy_loss.item())
                    self.batch_stats[b]["mean"]["value"].append(value_loss.item())
                    self.batch_stats[b]["mean"]["entropy"].append(entropy.item())
                    self.batch_stats[b]["mean"]["confidence"].append(torch.exp(log_action_probs).item())
                    if batch_loss != 0.0:
                        self.batch_stats[b]["mean"]["loss"].append(policy_loss.item()
                                                                   + 0.5 * value_loss.item() - 0.0001 * entropy.item())
                        # self.batch_stats[b]["mean"]["loss"].append(policy_loss.item()
                        #                                            + 0.5 * value_loss.item() - 0.01 * entropy.item())
                self.transitions[b] = []
            else:
                # Keep information about transitions for Truncated Backpropagation Through Time.
                # Reward will be set on the next call
                self.transitions[b].append([None, indexes[b], outputs[b], probs[b], values[b], done[b]])
            self.batch_stats[b]["max"]["score"].append(score_b/infos["game"][b].max_score)

        # Backprop
        if batch_loss != 0.0:
            batch_loss.backward(retain_graph=True)
            nn.utils.clip_grad_norm_(self.model.parameters(), 40)
            self.optimizer.step()
            self.optimizer.zero_grad()
        # if self.transitions:
        #     reward = [curr_score-prev_score for curr_score,prev_score in zip(score, self.last_score)] # Reward is the gain/loss in score.
        #     self.last_score = score
        #
        #     reward = [r + 100 if infos["won"][b] else r for b,r in enumerate(reward)]
        #     reward = [r - 100 if infos["lost"][b] else r for b,r in enumerate(reward)]
        #     self.transitions[-1][0] = reward # Update reward information.
        # if self.no_train_step % self.UPDATE_FREQUENCY == 0 or any(just_finished):
        #     # Update model
        #     returns, advantages = self._discount_rewards(values)
        #
        #     loss = 0
        #     for transition, ret, advantage in zip(self.transitions, returns, advantages):
        #         reward, indexes_, outputs_, values_, done_ = transition
        #
        #         advantage = advantage.detach()  # Block gradients flow here.
        #         probs = F.softmax(outputs_, dim=1)
        #         log_probs = torch.log(probs)
        #         log_action_probs = log_probs.gather(1, indexes_.view(batch_size,1))
        #         policy_loss = (-log_action_probs * advantage).sum()
        #         value_loss = (.5 * (values_ - ret) ** 2.).sum()
        #         entropy = (-probs * log_probs).sum()
        #         loss += policy_loss + 0.5 * value_loss - 0.0001 * entropy
        #
        #         self.stats["mean"]["reward"].extend(reward)
        #         self.stats["mean"]["policy"].append(policy_loss.item())
        #         self.stats["mean"]["value"].append(value_loss.item())
        #         self.stats["mean"]["entropy"].append(entropy.item())
        #         self.stats["mean"]["confidence"].extend(torch.exp(log_action_probs.squeeze(0)).tolist())
        #
        #     if self.no_train_step % self.LOG_FREQUENCY == 0:
        #         msg = "{}. ".format(self.no_train_step)
        #         # for key, val in self.stats["mean"].items():
        #         #     val = np.array(val)
        #         #     if len(val.shape) > 1:
        #         #         val = np.mean(val, axis=0)
        #         #     msg += " ".join("{}: {:.3f}".format(key, np.mean(val)))
        #         msg += "  " + "  ".join("{}: {:5.2f}".format(k, np.mean(v,axis=0)) for k, v in self.stats["mean"].items())
        #         msg += "  " + "  ".join("{}: {:5.2f}".format(k, np.max(v,axis=0)) for k, v in self.stats["max"].items())
        #         print(msg)
        #         self.stats = {"max": defaultdict(list), "mean": defaultdict(list)}
        #
        #     loss.backward()
        #     nn.utils.clip_grad_norm_(self.model.parameters(), 40)
        #     self.optimizer.step()
        #     self.optimizer.zero_grad()
        #
        #     self.transitions = []
        #     # self.model.reset_hidden(batch_size)
        # else:
        #     # Keep information about transitions for Truncated Backpropagation Through Time.
        #     self.transitions.append([None, indexes, outputs, values, done])  # Reward will be set on the next call

        self.last_score = tuple(last_score)
        self.last_done = done
        # self.last_score = [0.0 if done[b] else self.last_score[b] for b in
        #                    range(batch_size)]  # Will be starting a new episode. Reset the last score.
        if all(done): # Used at the end of the batch to update epsiode stats
            for b in range(batch_size):
                for k, v in self.batch_stats[b]["mean"].items():
                    self.stats["game"][k].append(np.mean(v, axis=0))
                for k, v in self.batch_stats[b]["max"].items():
                    self.stats["game"][k].append(np.max(v, axis=0))
        if self.comb_type == 'merge' and self.graph_emb_type is not None and 'world' in self.graph_type and 'local' in self.graph_type:
            self.world_graph = world_graph_copy
            self.local_graph = local_graph_copy
        if self.epsilon > 0.0:
            # rand_num = torch.rand((1,),device=self.device) #np.random.uniform(low=0.0, high=1.0, size=(1,))
            # less_than_epsilon = (rand_num < self.epsilon).long() # batch
            # greater_than_epsilon = 1 - less_than_epsilon
            # # choosen_idx = less_than_epsilon * sel_rand_action_idx + greater_than_epsilon * sel_action_idx
            # choosen_idx = less_than_epsilon * sel_rand_action_idx[b] + greater_than_epsilon * sel_action_idx[b]
            # action = actions[choosen_idx]
            if self.epsilon > 0.0:
                new_action = []
                for b,cmd in enumerate(action):
                    rand_num = torch.rand((1,), device=self.device)  # np.random.uniform(low=0.0, high=1.0, size=(1,))
                    less_than_epsilon = (rand_num < self.epsilon).long()  # batch
                    greater_than_epsilon = 1 - less_than_epsilon
                    choosen_idx = less_than_epsilon * sel_rand_action_idx[b] + greater_than_epsilon * sel_action_idx[b]
                    new_action.append(actions[b][choosen_idx])
                action = new_action
        return action
