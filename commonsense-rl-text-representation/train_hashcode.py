from distutils.log import info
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

from utils.textworld_utils import get_goal_graph
import gensim
import nltk
from nltk.tokenize import word_tokenize
from nltk.tag import pos_tag
import argparse
from collections import namedtuple
from agent import LanguageAgent
from embeddings.sentence_encoders import SentenceEncoder
from games import dataset
from train_agent import dump
import pandas as pd
from language_aware_agent import load_game_env, getUniqueFileHandler, update_results
from blindfolded.drrn import DRRN_Agent
from blindfolded.train import evaluate as hash_evaluate
from blindfolded.train import train as hash_train
from blindfolded.vec_env import VecEnv
from blindfolded.env import JerichoEnv


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def play(agent: DRRN_Agent, opt, args, random_action=False, **kwargs):
    """
    Makes the agent play the games.
    Args:
        agent(DRRN_Agent) : The agent to play the games.
        opt(Namespace) : A `Namespace` containing several options.
        batch_size(int) : Size of the batch to be processed.
        max_step_per_episode(int) : Maximum number of steps the agent can take in an episode.
        
        mode(str) : Agent mode {'train', 'test'}. Default='train'.
        training_size(int) : Size of the training.
        difficulty_level(str) : Level of difficulty of the game.
        game_dir(str) : Directory containing the game files.
        game_name(str) : The name of the game file. \
                         Default='*.ulx' searches for all games in `game_dir`.
        verbose(bool) : Run in verbose mode. Default=`False`.
        random_action(bool) : If True, the agent will perform random actions.
        **kwargs(dict) : Extra keyword arguments.
    
    Returns:
        play_results(dict) : Results in dictionary form with columns oriented by keys and rows by list index.

    """
    filter_examine_cmd = True  # Filter command 'examine'. It is not useful to the agent.

    if random_action:
        action_type = 'random'
    else:
        action_type = 'lm'

    infos_to_request = EnvInfos(description=True, inventory=True, admissible_commands=True,won=True, lost=True,location = True,
                        last_action=True,game=True,facts=True,entities=True) # Last line needed for ground truth local graph
    infos_to_request.max_score = True  # Needed to normalized the scores.
    env, game_file_names = load_game_env(opt, infos_to_request)

    if opt.mode == 'train' and opt.train_and_test:
        # Loads all the valid and test games to evaluate on the fly
        pre_mode = opt.mode
        opt.mode = "valid"
        env_valid, game_files_valid = load_game_env(opt, infos_to_request)
        opt.mode = 'test'
        env_test, game_files_test = load_game_env(opt, infos_to_request)
        opt.mode = pre_mode

    goal_graphs = {}
    for game_file in env.gamefiles:
        goal_graph = get_goal_graph(game_file)
        if goal_graph:
            game_id = game_file.split('-')[-1].split('.')[0]
            goal_graphs[game_id] = goal_graph
    total_games_count = len(game_file_names)
    game_identifiers, avg_moves, avg_scores, avg_norm_scores, max_poss_scores = [], [], [], [], []   

    play_results = dict()
    
    play_results['scores'] = list()
    play_results['norm_scores'] = list()
    play_results['moves'] = list()
    play_results['max_scores'] = list()
    play_results['game_identifiers'] = list()
    play_results['no_episodes'] = list()
    play_results['modes'] = list()
    play_results['run_nums'] = list()

    for no_episode in (range(opt.nepisodes)):
        if not random_action:
            random.seed(no_episode)
            np.random.seed(no_episode)
            torch.manual_seed(no_episode)
            if torch.cuda.is_available():
                torch.cuda.manual_seed(no_episode)
            env.seed(no_episode)
        
        avg_eps_moves, avg_eps_scores, avg_eps_norm_scores = [], [], []
        num_games = total_games_count
        game_max_scores = []
        game_names = []

        # Keep track of the running loss while training
        running_loss = 0
        best_avg_score = 0
        while num_games > 0:
            obs, infos = env.reset()  # Start new episode.

            batch_size = len(obs)
            num_games -= len(obs)
            max_scores = []
            game_ids = []

            if opt.verbose:
                print()
                print(obs)
                print(infos)
                print("---"*10)

            for b, game in enumerate(infos["game"]):
                max_scores.append(game.max_score)
                if "uuid" in game.metadata:
                    game_id = game.metadata["uuid"].split('-')[-1]
                    game_ids.append(game_id)
                    game_names.append(game_id)
                    game_max_scores.append(game.max_score)
            
            if not game_ids:
                game_ids = range(num_games,num_games+batch_size)
                game_names.extend(game_ids)

            commands = ["restart"]*len(obs)
            scored_commands = [[] for b in range(batch_size)]
            last_scores = [0.0]*len(obs)
            scores = [0.0]*len(obs)
            dones = [False]*len(obs)
            nb_moves = [0]*len(obs)
            previous_score = [0.0] * batch_size

            # Train agent
            # h_env = JerichoEnv(args.rom_path, args.seed, args.env_step_limit, get_valid=True, cache=None, args=args)
            # envs = [JerichoEnv(args.rom_path, args.seed, args.env_step_limit, get_valid=True, cache=cache, args=args) for _ in range(args.num_envs)]
            # h_envs = VecEnv(args.num_envs, env)
            scores, nb_moves = hash_train(agent, None, env, opt.max_step_per_episode, 1,
                                          100, 100, 100, r_for=0)

            if opt.verbose:
                print(".", end="")
            avg_eps_moves.extend(nb_moves)
            avg_eps_scores.extend(scores)
            avg_eps_norm_scores.extend([score/max_score for score, max_score in zip(scores, max_scores)])

            play_results = update_results(play_results, scores, nb_moves, max_scores,
                                          game_names, 'train', no_episode, opt.run_no)

        if opt.verbose:
            print("*", end="")

        if no_episode % opt.eval_frequency == 0 or no_episode >= opt.nepisodes - 1:
            if opt.mode == 'train' and opt.train_and_test:
                # Run valid and test evaluations
                for env_eval, mode_eval in zip([env_valid, env_test], ['valid', 'test']):
                    print("- Begin episode eval:", mode_eval)
                    obs, infos = env_eval.reset()  # Start episode (eval)
                    max_scores_eval = list()
                    game_ids_eval = list()
                    for b, game in enumerate(infos["game"]):
                        max_scores_eval.append(game.max_score)
                        if "uuid" in game.metadata:
                            game_id = game.metadata["uuid"].split('-')[-1]
                            game_ids_eval.append(game_id)
                    # Reset lists
                    scores = [0.0]*len(obs)
                    nb_moves = [0]*len(obs)   
                    
                    scores, nb_moves = hash_evaluate(agent, env_eval, opt.max_step_per_episode)

                    play_results = update_results(play_results, scores, nb_moves, max_scores_eval,
                                game_ids_eval, mode_eval, no_episode, opt.run_no)

        game_identifiers.append(game_names)
        avg_moves.append(avg_eps_moves) # episode x # games
        avg_scores.append(avg_eps_scores)
        avg_norm_scores.append(avg_eps_norm_scores)
        max_poss_scores.append(game_max_scores)
        if (no_episode + 1) % 50 == 0:
            pass

    game_identifiers = np.array(game_identifiers)
    avg_moves = np.array(avg_moves)
    avg_scores = np.array(avg_scores)
    avg_norm_scores = np.array(avg_norm_scores)
    max_poss_scores = np.array(max_poss_scores)

    if opt.verbose:
        idx = np.apply_along_axis(np.argsort, axis=1, arr=game_identifiers)
        game_avg_moves = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_moves))), axis=0)
        game_norm_scores = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_norm_scores))), axis=0)
        game_avg_scores = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_scores))), axis=0)

        msg = "\nGame Stats:\n-----------\n" + "\n".join(
            "  Game_#{} = Score: {:5.2f} Norm_Score: {:5.2f} Moves: {:5.2f}/{}".format(game_no,avg_score,
                                                                                            norm_score, avg_move,
                                                                                            opt.max_step_per_episode)
            for game_no, (norm_score, avg_score, avg_move) in
            enumerate(zip(game_norm_scores, game_avg_scores, game_avg_moves)))

        print(msg)

        total_avg_moves = np.mean(game_avg_moves)
        total_avg_scores = np.mean(game_avg_scores)
        total_norm_scores = np.mean(game_norm_scores)
        msg = opt.mode+" stats: avg. score: {:4.2f}; norm. avg. score: {:4.2f}; avg. steps: {:5.2f}; \n"
        print(msg.format(total_avg_scores, total_norm_scores,total_avg_moves))

    return play_results


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_dir', default='logs')
    parser.add_argument('--load', default=None)
    parser.add_argument('--spm_path', default='unigram_8k.model')
    parser.add_argument('--rom_path', default='zork1.z5')
    parser.add_argument('--env_step_limit', default=100, type=int)
    parser.add_argument('--seed', default=0, type=int)
    parser.add_argument('--num_envs', default=8, type=int)
    parser.add_argument('--max_steps', default=100000, type=int)
    parser.add_argument('--update_freq', default=1, type=int)
    parser.add_argument('--checkpoint_freq', default=10000, type=int)
    parser.add_argument('--eval_freq', default=5000, type=int)
    parser.add_argument('--log_freq', default=100, type=int)
    parser.add_argument('--memory_size', default=10000, type=int)
    parser.add_argument('--memory_alpha', default=.4, type=float)
    parser.add_argument('--batch_size', default=64, type=int)
    parser.add_argument('--gamma', default=.9, type=float)
    parser.add_argument('--learning_rate', default=0.0001, type=float)
    parser.add_argument('--clip', default=5, type=float)
    parser.add_argument('--embedding_dim', default=128, type=int)
    parser.add_argument('--hidden_dim', default=128, type=int)

    parser.add_argument('--wandb', default=1, type=int) 

    parser.add_argument('--type_inv', default='decode') 
    parser.add_argument('--type_for', default='ce') 
    parser.add_argument('--w_inv', default=0, type=float) 
    parser.add_argument('--w_for', default=0, type=float) 
    parser.add_argument('--w_act', default=0, type=float) 
    parser.add_argument('--r_for', default=0, type=float) 

    parser.add_argument('--nor', default=0, type=int, help='no game reward') 
    parser.add_argument('--randr', default=0, type=int, help='random game reward by objects and locations within episode') 
    parser.add_argument('--perturb', default=0, type=int, help='perturb state and action') 

    parser.add_argument('--hash_rep', default=0, type=int, help='hash for representation') 
    parser.add_argument('--act_obs', default=0, type=int, help='action set as state representation') 
    parser.add_argument('--fix_rep', default=0, type=int, help='fix representation') 
    return parser.parse_known_args()[0]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--emb_type", dest="emb_type", 
                        choices=["hash"],
                        default="hash",
                        help="Name of the embedding type to use.")
    parser.add_argument("--train_lm", action="store_true", 
                        help="Trains/fine-tunes the language model in the RL training.")
    parser.add_argument("--default_pooling", choices=['mean', 'weighted_mean'], default='mean',
                        help='The pooling strategy to be used by the language model (if applicable).')
    parser.add_argument("--scorer_type", default="lm-encoder", help="Type of scorer to use.")
    parser.add_argument("--nruns", type=int, default=10, help="No. of runs.")
    parser.add_argument('--runid', type=int, default=0)
    parser.add_argument("--game_name", dest="game_name", type=str, 
                        help="Name of the game file to play.")
    parser.add_argument('--results_dir', default='./results', help='Path to the results files')    
    parser.add_argument("--model-type", dest="model_type", type=str, default="simple",
                        help="Model type")
    parser.add_argument("--episodes", type=int, default=100, help="No. of episodes.")
    parser.add_argument("--gamma", type=float, default=1.0, help="Discount factor.")
    parser.add_argument("--device", type=str, default=device,
                            help="CUDA device")
    parser.add_argument("--seed", type=int, default=42, help="Random seed initializer")
    parser.add_argument('--train_and_test', action='store_true', help="Performs testing immediately after training an episode.")
    parser.add_argument("--eval_frequency", type=int, default=1,
                        help="How often to evaluate trained models (1 for every episode, 10 for every 10 episodes, etc.).")
    parser.add_argument('--game_dir', default='./games/iqa/', 
                        help='Location of the game e.g ./games/testbed')
    parser.add_argument('--training_size', type=int, choices=[0, 1, 10, 20, 100], default=0,
                        help='Number of available games. Use 0 for all the games in the folder.')
    parser.add_argument('--hist_scmds_size', type=int, default=3, help='Number of recent scored command history to use')    
    parser.add_argument('--egreedy_epsilon', type=float, default=0.0, help="Epsilon for the e-greedy exploration")
    parser.add_argument("--epsilon_decay", type=float, default=0.01, help="How much to decay epsilon.")
    parser.add_argument('--batch_size', type=int, default='1', help='Number of the games per batch')    
    parser.add_argument('--difficulty_level', default='',
                        help='difficulty level of the games')
    parser.add_argument("--random_action", action="store_true", 
                        help="The agent chooses actions at random.")
    parser.add_argument('--no_train_episodes', type=int, default=100)
    parser.add_argument('--no_eval_episodes', type=int, default=5)
    parser.add_argument('--train_max_step_per_episode', type=int, default=50)
    parser.add_argument('--eval_max_step_per_episode', type=int, default=50)
    parser.add_argument('--verbose', action='store_true', default=False)

    opt = parser.parse_args()

    args = parse_args()
    args.hash_rep = 1  # toggle hash rep
    print(args)
    agent = DRRN_Agent(args)

    # === Read params
    random_action = opt.random_action

    # Prepare output filename
    output_file = "%s_%s_%d_runs_%d_episodes_%d_hsize_%.2f_eps_%s_%d_runId_%d_steps" \
                    % ("%s+%s+%s" % 
                      (opt.emb_type, opt.scorer_type, opt.default_pooling if opt.train_lm else 'no_tuning'), 
                       opt.game_dir.split('/')[-1], opt.nruns, 
                       opt.no_train_episodes, opt.hist_scmds_size, opt.egreedy_epsilon,
                       opt.difficulty_level, opt.runid, opt.train_max_step_per_episode)
    opt.results_filename = os.path.join(opt.results_dir, output_file)
    print("\n * Output file", opt.results_filename)

    # Output dir guard
    if not os.path.exists(opt.results_dir):
        os.makedirs(opt.results_dir)

    # Toggle training mode
    opt.mode = "train"
    opt.nepisodes = opt.no_train_episodes  # for training
    opt.max_step_per_episode=opt.train_max_step_per_episode

    # Set initial seeds
    random.seed(opt.seed)
    np.random.seed(opt.seed)
    torch.manual_seed(opt.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(opt.seed)

    fout = getUniqueFileHandler(opt.results_filename)
    result_dataframe = None
    for r_i in range(0, opt.nruns):

        print("---")
        print("RUN #%d" % r_i)
        opt.mode = 'train'
        opt.nepisodes = opt.no_train_episodes  # for training
        opt.run_no = r_i
        t0 = time()
        # agent = LanguageAgent(seed=1, encoder_type=emb_type, device=opt.device,
        #                       scorer_type=opt.scorer_type, egreedy_epsilon=opt.egreedy_epsilon,
        #                       e_decay=opt.epsilon_decay)

        agent = DRRN_Agent(args)
        play_results = play(agent, opt, args, random_action=random_action)
        play_results = pd.DataFrame(play_results)
        if result_dataframe is None:
            result_dataframe = pd.DataFrame(play_results)
        else:
            result_dataframe = pd.concat((result_dataframe, play_results))

        print("> Trained in %.2f secs" % (time() - t0))

    pickle.dump(result_dataframe, fout)
    fout.close()

if __name__=='__main__':
    main()