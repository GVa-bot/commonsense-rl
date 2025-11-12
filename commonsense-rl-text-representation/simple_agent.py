import re
from typing import List, Mapping, Any, Optional
from collections import defaultdict
import os
import io
import numpy as np
from glob import glob
import matplotlib.pyplot as plt
import seaborn as sns
import textworld
import textworld.gym
from textworld import EnvInfos
import gym
import random
from time import time
import torch
import torch.nn as nn
from torch import optim
import torch.nn.functional as F
import pickle
import gensim.downloader as api
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
import gensim
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag


def getUniqueFileHandler(results_filename,ext='.pkl',mode='wb'):
    index =''
    while True:
        if not os.path.isfile(results_filename + index + ext):
            return io.open(results_filename + index + ext, mode)
        else:
            if index:
                index = '(' + str(int(index[1:-1]) + 1) + ')'  # Append 1 to number in brackets
            else:
                index = '(1)'
            pass  # Go and try create file again


def emb_layer(keyed_vectors, trainable=False):
    """Create an Embedding layer from the supplied gensim keyed_vectors."""
    emb_weights = torch.Tensor(keyed_vectors.syn0)
    emb = nn.Embedding(*emb_weights.shape)
    emb.weight = nn.Parameter(emb_weights)
    emb.weight.requires_grad = trainable
    return emb


def play(agent, path, max_step=50, nb_episodes=10, verbose=True,run_no = 1,log_file_loc=None):
    infos_to_request = agent.infos_to_request
    infos_to_request.max_score = True  # Needed to normalize the scores.

    gamefiles = [path]
    if os.path.isdir(path):
        gamefiles = glob(os.path.join(path, "*.ulx"))

    env_id = textworld.gym.register_games(gamefiles,
                                          request_infos=infos_to_request,
                                          max_episode_steps=max_step)
    env = gym.make(env_id)  # Create a Gym environment to play the text game.
    if verbose:
        if os.path.isdir(path):
            print(os.path.dirname(path), end="")
        else:
            print(os.path.basename(path), end="")

    # Collect some statistics: nb_steps, final reward.
    avg_moves, avg_scores, avg_norm_scores = [], [], []
    cmd_log = []
    for no_episode in range(nb_episodes):
        obs, infos = env.reset()  # Start new episode.

        score = 0
        done = False
        nb_moves = 0
        while not done:
            command = agent.act(obs, score, done, infos)
            obs, score, done, infos = env.step(command)
            nb_moves += 1
            cmd_log_str = str(run_no)+','+str(no_episode) + ',' + command + ',' + str(score)
            cmd_log.append(cmd_log_str)
        agent.act(obs, score, done, infos)  # Let the agent know the game is done.

        if verbose:
            print(".", end="")
        avg_moves.append(nb_moves)
        avg_scores.append(score)
        avg_norm_scores.append(score / infos["max_score"])


    env.close()
    msg = "  \tavg. steps: {:5.1f}; avg. score: {:4.1f} / {}."
    if verbose:
        if os.path.isdir(path):
            print(msg.format(np.mean(avg_moves), np.mean(avg_norm_scores), 1))
        else:
            print(msg.format(np.mean(avg_moves), np.mean(avg_scores), infos["max_score"]))
        if log_file_loc is not None and run_no <25 or run_no>174:
            with open( log_file_loc+'_run'+str(run_no)+'.log','w') as log_file_handler:
                log_file_handler.writelines("%s\n" % cmd_log_str for cmd_log_str in cmd_log)
        # plt.plot(avg_scores, markevery=20,alpha = 0.7,label = 'run'+str(run_no))

    return avg_scores,avg_moves,cmd_log


class CommandScorer(nn.Module):
    def __init__(self,emb_type,input_size, hidden_size,seed = 42):
        super(CommandScorer, self).__init__()
        torch.manual_seed(seed)  # For reproducibility
        # self.embedding = nn.Embedding.from_pretrained(emb_weights)

        try:
            if emb_type =='w2v':
                emb_model = gensim.models.KeyedVectors.load_word2vec_format('GoogleNews-vectors-negative300.bin', binary=True,limit=500000)
            elif emb_type == 'glove':
                emb_model = api.load("glove-wiki-gigaword-300")
            elif emb_type == 'random':
                emb_model =[]
        except:
            raise NotImplementedError

        if emb_type=='random':
            self.embedding =nn.Embedding(input_size, hidden_size)
        else:
            self.embedding = emb_layer(emb_model)
        #self.embedding = nn.Embedding(input_size, hidden_size)
        # if emb_weights.dtype == 'torch.float32':
        #     self.embedding = nn.Embedding.from_pretrained(emb_weights)
        # else:
        #     self.embedding = nn.Embedding(input_size, hidden_size)

        self.encoder_gru = nn.GRU(hidden_size, hidden_size)
        self.cmd_encoder_gru = nn.GRU(hidden_size, hidden_size)
        self.state_gru = nn.GRU(hidden_size, hidden_size)
        self.hidden_size = hidden_size
        self.state_hidden = torch.zeros(1, 1, hidden_size, device=device)
        self.critic = nn.Linear(hidden_size, 1)
        self.att_cmd = nn.Linear(hidden_size * 2, 1)

    def forward(self, obs, commands, **kwargs):
        input_length = obs.size(0)
        batch_size = obs.size(1)
        nb_cmds = commands.size(1)

        embedded = self.embedding(obs)
        encoder_output, encoder_hidden = self.encoder_gru(embedded)
        state_output, state_hidden = self.state_gru(encoder_hidden, self.state_hidden)
        self.state_hidden = state_hidden
        value = self.critic(state_output)

        # Attention network over the commands.
        cmds_embedding = self.embedding.forward(commands)
        _, cmds_encoding_last_states = self.cmd_encoder_gru.forward(cmds_embedding)  # 1 x cmds x hidden

        # Same observed state for all commands.
        cmd_selector_input = torch.stack([state_hidden] * nb_cmds, 2)  # 1 x batch x cmds x hidden

        # Same command choices for the whole batch.
        cmds_encoding_last_states = torch.stack([cmds_encoding_last_states] * batch_size,
                                                1)  # 1 x batch x cmds x hidden

        # Concatenate the observed state and command encodings.
        cmd_selector_input = torch.cat([cmd_selector_input, cmds_encoding_last_states], dim=-1)

        # Compute one score per command.
        scores = F.relu(self.att_cmd(cmd_selector_input)).squeeze(-1)  # 1 x Batch x cmds

        probs = F.softmax(scores, dim=2)  # 1 x Batch x cmds
        index = probs[0].multinomial(num_samples=1).unsqueeze(0)  # 1 x batch x indx
        return scores, index, value

    def reset_hidden(self, batch_size):
        self.state_hidden = torch.zeros(1, batch_size, self.hidden_size, device=device)


class NeuralAgent:
    """ Simple Neural Agent for playing TextWorld games. """
    MAX_VOCAB_SIZE = 1000
    UPDATE_FREQUENCY = 10
    LOG_FREQUENCY = 1000
    GAMMA = 0.9


    def __init__(self,emb_type, seed=42) -> None:
        self._initialized = False
        self._epsiode_has_started = False
        self.id2word = ["<PAD>", "<UNK>"]
        self.word2id = {w: i for i, w in enumerate(self.id2word)}



        # self.emb_weights = torch.FloatTensor(emb_model.vectors)
        self.seed = seed

        self.model = CommandScorer(emb_type=emb_type,input_size=self.MAX_VOCAB_SIZE, hidden_size=300,seed=self.seed)
        if torch.cuda.is_available():
            self.model.cuda()
        self.optimizer = optim.Adam(self.model.parameters(), 0.00003)

        self.mode = "test"

    def train(self):
        self.mode = "train"
        self.stats = {"max": defaultdict(list), "mean": defaultdict(list)}
        self.transitions = []
        self.model.reset_hidden(1)
        self.last_score = 0
        self.no_train_step = 0

    def test(self):
        self.mode = "test"
        self.model.reset_hidden(1)

    @property
    def infos_to_request(self) -> EnvInfos:
        return EnvInfos(description=True, inventory=True, admissible_commands=True,
                        won=True, lost=True)

    def _get_word_id(self, word): # for Random Embedding only, modify this for a specific embeddings with the corresponding word2id
        if word not in self.word2id:
            if len(self.word2id) >= self.MAX_VOCAB_SIZE:
                return self.word2id["<UNK>"]

            self.id2word.append(word)
            self.word2id[word] = len(self.word2id)

        return self.word2id[word]

    def _tokenize(self, text):
        # Simple tokenizer: strip out all non-alphabetic characters.
        text = re.sub("[^a-zA-Z0-9\- ]", " ", text)
        word_ids = list(map(self._get_word_id, text.split()))
        return word_ids

    def _process(self, texts):
        texts = list(map(self._tokenize, texts))
        max_len = max(len(l) for l in texts)
        padded = np.ones((len(texts), max_len)) * self.word2id["<PAD>"]

        for i, text in enumerate(texts):
            padded[i, :len(text)] = text

        padded_tensor = torch.from_numpy(padded).type(torch.long).to(device)
        padded_tensor = padded_tensor.permute(1, 0)  # Batch x Seq => Seq x Batch
        return padded_tensor

    def _discount_rewards(self, last_values):
        returns, advantages = [], []
        R = last_values.data
        for t in reversed(range(len(self.transitions))):
            rewards, _, _, values = self.transitions[t]
            R = rewards + self.GAMMA * R
            adv = R - values
            returns.append(R)
            advantages.append(adv)

        return returns[::-1], advantages[::-1]

    def preprocess(self,sent):
        is_noun = lambda pos: pos[:2] == 'NN'

        sent = nltk.word_tokenize(sent)
        nouns = [word for (word, pos) in nltk.pos_tag(sent) if is_noun(pos)]

        return nouns

    def act(self, obs: str, score: int, done: bool, infos: Mapping[str, Any]) -> Optional[str]:

        # Build agent's observation: feedback + look + inventory.
        input_ = "{}\n{}\n{}".format(obs, infos["description"], infos["inventory"])
        prep_desc = self.preprocess(infos["description"])

        # Tokenize and pad the input and the commands to chose from.
        input_tensor = self._process([input_])
        commands_tensor = self._process(infos["admissible_commands"])

        # Get our next action and value prediction.
        outputs, indexes, values = self.model(input_tensor, commands_tensor)
        action = infos["admissible_commands"][indexes[0]]

        if self.mode == "test":
            if done:
                self.model.reset_hidden(1)
            return action

        self.no_train_step += 1

        if self.transitions:
            reward = score - self.last_score  # Reward is the gain/loss in score.
            self.last_score = score
            if infos["won"]:
                reward += 100
            if infos["lost"]:
                reward -= 100

            self.transitions[-1][0] = reward  # Update reward information.

        self.stats["max"]["score"].append(score)
        if self.no_train_step % self.UPDATE_FREQUENCY == 0:
            # Update model
            returns, advantages = self._discount_rewards(values)

            loss = 0
            for transition, ret, advantage in zip(self.transitions, returns, advantages):
                reward, indexes_, outputs_, values_ = transition

                advantage = advantage.detach()  # Block gradients flow here.
                probs = F.softmax(outputs_, dim=2)
                log_probs = torch.log(probs)
                log_action_probs = log_probs.gather(2, indexes_)
                policy_loss = (-log_action_probs * advantage).sum()
                value_loss = (.5 * (values_ - ret) ** 2.).sum()
                entropy = (-probs * log_probs).sum()
                loss += policy_loss + 0.5 * value_loss - 0.0001 * entropy

                self.stats["mean"]["reward"].append(reward)
                self.stats["mean"]["policy"].append(policy_loss.item())
                self.stats["mean"]["value"].append(value_loss.item())
                self.stats["mean"]["entropy"].append(entropy.item())
                self.stats["mean"]["confidence"].append(torch.exp(log_action_probs).item())

            if self.no_train_step % self.LOG_FREQUENCY == 0:
                msg = "{}. ".format(self.no_train_step)
                msg += "  ".join("{}: {:.3f}".format(k, np.mean(v)) for k, v in self.stats["mean"].items())
                msg += "  " + "  ".join("{}: {}".format(k, np.max(v)) for k, v in self.stats["max"].items())
                msg += "  vocab: {}".format(len(self.id2word))
                print(msg)
                self.stats = {"max": defaultdict(list), "mean": defaultdict(list)}

            loss.backward()
            nn.utils.clip_grad_norm_(self.model.parameters(), 40)
            self.optimizer.step()
            self.optimizer.zero_grad()

            self.transitions = []
            self.model.reset_hidden(1)
        else:
            # Keep information about transitions for Truncated Backpropagation Through Time.
            self.transitions.append([None, indexes, outputs, values])  # Reward will be set on the next call

        if done:
            self.last_score = 0  # Will be starting a new episode. Reset the last score.

        return action

if __name__ == '__main__':
    random.seed(42)

    emb_type = 'glove'

    scores_runs = []
    moves_runs = []
    test_scores_runs = []
    test_moves_runs = []
    cmd_log_runs = []
    test_cmd_log_runs = []
    game_name = '*'
    model_type = 'simple'
    #game_name = 'custom_game_2rooms_10obj_5quest_seed1234'
    runs = 10
    episodes = 500

    results_dir = './logs/'
    results_filename = results_dir + model_type+'_'+game_name + '_score_' + emb_type + 'type_' + str(runs) + 'runs' + str(
        episodes) + 'episodes'

    seeds = [random.randint(1, 100) for _ in range(runs)]
    for n in range (0, runs):
        agent = NeuralAgent(emb_type,seeds[n])
        print("Training")
        agent.train()  # Tell the agent it should update its parameters.
        starttime = time()
        print("\n RUN ", n, "\n")
        scores,moves,cmd_log = play(agent, "./games/testbed/"+game_name+".ulx",nb_episodes=episodes, verbose=True,run_no=n,log_file_loc=results_filename)  # Dense rewards game.
        scores_runs.append(scores)
        moves_runs.append(moves)
        cmd_log_runs.append(cmd_log)
        print("Trained in {:.2f} secs".format(time() - starttime))

        print("Testing ")
        agent.test()
        test_scores, test_moves, test_cmd_log = play(agent, "./games/testbed/" + game_name + ".ulx", verbose=True)
        test_scores_runs.append(test_scores)
        test_moves_runs.append(test_moves)
        test_cmd_log_runs.append(test_cmd_log)

    scn = np.array(scores_runs)
    mean_scn = np.mean(scn, axis=0)
    std_scn = np.std(scn, axis=0)
    sns.tsplot(np.array([mean_scn, mean_scn - std_scn, mean_scn + std_scn]), ci='sd')
    # plt.plot(mean_scn, markevery=20, alpha=0.7, label='Avg. Scores')
    # plt.fill_between(list(range(episodes)),mean_scn - std_scn, mean_scn + std_scn)
    plt.xlabel("Episodes")
    plt.ylabel("Score")
    plt.title("Game :" + game_name)


    ### Dump log files ......
    results_ofile = getUniqueFileHandler(results_filename, ext='.pdf')
    plt.legend()
    plt.savefig(results_ofile, format='pdf', dpi=300)

    str_result = {'scores_runs': scores_runs, 'moves_runs': moves_runs, 'test_scores_runs': test_scores_runs,
                  'test_moves_runs': test_moves_runs, 'cmd_log_runs': cmd_log_runs,
                  'test_cmd_log_runs': test_cmd_log_runs}
    results_ofile = getUniqueFileHandler(results_filename)
    pickle.dump(str_result, results_ofile)
