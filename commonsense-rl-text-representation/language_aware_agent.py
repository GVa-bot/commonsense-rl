from distutils.log import info
import os
import io
import numpy as np
import random
from time import time
import torch
from torch.nn import CosineEmbeddingLoss
import pickle
import sys

from utils.textworld_utils import get_goal_graph
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
import argparse
from collections import namedtuple
from agent import LanguageAgent
from games import dataset
from train_agent import dump
import pandas as pd

# Perturbation and simplifications
from perturbations import Paraphraser, Synset
from simplify_observation import attention_simplify, pos_simplify, get_tokens_and_attentions, shuffle_obs

import spacy
nlp = spacy.load('en_core_web_sm')

"""
Language aware agent.
Extends `train_agent.py` to update language representation.
"""

os.environ['TOKENIZERS_PARALLELISM'] = 'true'

def getUniqueFileHandler(results_filename,ext='.pkl',mode='wb'):
    index =''
    while True:
        if not os.path.isfile(results_filename + index + ext):
            return io.open(results_filename + index + ext, mode, 0)  # 0 toggles off buffering
        else:
            if index:
                index = '(' + str(int(index[1:-1]) + 1) + ')'  # Append 1 to number in brackets
            else:
                index = '(1)'
            pass  # Go and try create file again


def parse_jericho_info(obs, env, dones, infos):
    """
    Get information from Jericho FrotzEnv `env` and place it in the corresponding key in dictionary `infos`.

    Args:
        env(jericho.FrotzEnv) : The Jericho game environment.
        infos(dict) : The dictionary of infos.
    
    Returns:
        infos_(dict) : The modified version of infos.
    """


    # Cast dones to list
    dones = list(dones)

    # Reshape `infos` to match the correct one
    # I.e.: mapping of key -> list()
    new_infos = {}
    for key in infos[0]:
        new_infos[key] = list()
    for i in infos:
        for k in new_infos:
            new_infos[k].append(i[k])
    infos = new_infos

    # Batch process
    inventory = [e.get_inventory() for e in env]
    max_score = [e.get_max_score() for e in env]
    admissible_commands = [e.get_valid_actions() for e in env]

    # infos['inventory'] = [inventory]
    # infos['max_score'] = [max_score]

    infos['inventory'] = inventory
    infos['max_score'] = max_score

    # Note: containerization bug in Zork 1 - remove 'put sack in ...' actions because it causes the program to get stuck.
    # As of Jericho==3.1.0 it is still not fixed.
    # See: https://github.com/microsoft/jericho/issues/53 
    infos['admissible_commands'] = [[cmd for cmd in ad_cmd if 'put sack in' not in cmd and cmd != 'put all in nest'] \
                                     for ad_cmd in admissible_commands]

    infos['won'] = [e.victory() for e in env]
    infos['lost'] = [e.game_over() for e in env]

    # obs = [obs]
    # dones = [dones]
    scores = [e.get_score() for e in env]

    if 'description' not in infos:
        _look, _score, _done, _infos = zip(*[e.step("look") for e in env])
        infos['description'] = _look
    if 'done' in infos:
        dones = infos['done']

    return obs, scores, dones, infos


def load_game_env(opt, infos_to_request):
    """
    Load TextWorld Commonsense Games.
    opt(Namespace) : Options containing fields like `game_path`, `game_name`, and others required to load the games.
    infos_to_request(Namedtuple) : Infos to be exposed by Gym.

    Returns:
        env(Gym.env) : Environment generator.
        game_file_names(list) : List of game files.
    """
    train_size = "_" + str(opt.training_size) if opt.training_size in [1, 10, 20, 100] else ""
    game_folder = opt.mode + train_size if opt.mode == "train" else opt.mode
    # game_path = opt.game_dir + "/" + (
            # str(opt.difficulty_level) + "/" + game_folder if opt.difficulty_level != '' else opt.game_dir + "/" + game_folder)
    is_jericho_game = False

    if 'iqa' in opt.game_dir:
        game_folder = opt.mode
        game_path = os.path.join(opt.game_dir, opt.difficulty_level, game_folder) if opt.difficulty_level != '' \
                    else os.path.join(opt.game_dir, game_folder)
    elif 'gata' in opt.game_dir:
        game_path = os.path.join(opt.game_dir, game_folder, opt.difficulty_level)
    elif 'jericho' in opt.game_dir:
        game_path = opt.game_dir
        is_jericho_game = True

    if opt.game_name:
        game_path = os.path.join(game_path, opt.game_name)

    env, game_file_names = dataset.get_game_env(game_path, infos_to_request, opt.max_step_per_episode, opt.batch_size,
                                                opt.mode, opt.verbose, is_jericho_game)
    print("Games loaded", game_file_names)
    return env, game_file_names


def update_results(play_results, scores, nb_moves, max_scores, game_identifiers, mode, no_episode, run_no, running_steps):
        """
        Updates results dictionary by appending the scores properly.

        Args:
            play_results(dict) : Current play results.
            scores(list) : List of scores (batched per game).
            nb_moves(list) : List of number of movements (batch per game).
            max_scores(list) : List of max scores of each game.
            game_identifiers(list) : The game ids.
            mode(str) : The running mode. One of {'train', 'valid', 'test'}.
            no_episode(int) : The number of current episode.
            no_run(int) : The number of the current run.
            running_steps(int) : Running no. of steps (runs across episodes).
        
        Returns:
            play_results(dict) : The updated result dict.
        """
        for scr, mv, mx_scr, g_id in zip(scores, nb_moves, max_scores, game_identifiers):
            play_results['no_episodes'].append(no_episode)
            play_results['scores'].append(scr)
            play_results['moves'].append(mv)
            play_results['max_scores'].append(mx_scr)
            play_results['norm_scores'].append(scr/mx_scr)
            play_results['game_identifiers'].append(g_id)
            play_results['modes'].append(mode)
            play_results['run_nums'].append(run_no)
            play_results['num_steps'].append(running_steps)
        
        return play_results


def update_agent(agent, train_lm=False, batch_size=1, paraphraser=None, substitute=None,
                 lambda_p=1):
    """
    Update the agent's weights based on the current memory.

    Args:
        agent(LanguageAgent) : The agent to be updated.
        train_lm(bool) : Whether to train the underlying language model. Default=False.
        batch_size(int) : The size of the game batch. Default=1.
        paraphraser(perturbations.Paraphraser) : A model to generate paraphrasings of observations. Default is `None`.
        substitute(perturbations.Synset) : A lexical substitution model to replace words in the observations. Default is `None`.
        lambda_p (float) : Regularization factor for the paraphrasing loss.

    Returns:
        agent(LanguageAgent) : The update agent.
    """

    for b in range(batch_size):
        if len(agent.experience_memory[b]) == 0:
            continue
        states = [exp['s_t'] for exp in agent.experience_memory[b]]
        cmds = [exp['a_t'] for exp in agent.experience_memory[b]]
        targets = [exp['r_t'] if not exp['s_t+1'] else exp['r_t'] + agent.gamma * exp['q_t+1']
                    for exp in agent.experience_memory[b]]
        rewards = [exp['r_t'] for exp in agent.experience_memory[b]]

        agent.scorer.reset_hidden()
        agent.scorer.optimizer.zero_grad(set_to_none=True)

        if train_lm:
            if len(states) > 20:
                sample = list()  # Sample transitions
                for x, c, y, r in zip(states, cmds, targets, rewards):
                    if r <= 0:  # Non-positive reward, discard with a 80% chance
                        if np.random.random() < 0.8:
                            continue
                    if len(sample) < 100 or r > 0:
                        # After 100 samples. only accept positive rewards (Alpha-Beta sampling)
                        sample.append((x, c, y)) 
                # Re-assign sample to original variables                            
                if len(sample) > 2:
                    states, cmds, targets = zip(*sample)
            print("Training size", len(states), torch.cuda.mem_get_info())

        # targets = torch.Tensor(targets).to(agent.device)
        targets_final = list()  # Collect sampled transitions values
        q_values = list()
        for x, c, y, r in zip(states, cmds, targets, rewards):
            if r == 0 and np.random.random() > 0.4:
                # Only keep a fraction of negative rewards (AB memory sampling)
                continue
            q_value, state_hidden = agent.scorer(x, c, no_grad=not train_lm)
            agent.scorer.state_hidden = state_hidden
            q_values.append(q_value)
            targets_final.append(y)

        if len(q_values) == 0:  # no valid actions found
            return

        targets = torch.Tensor(targets_final).to(agent.device)  # to tensor
        q_values = torch.cat(q_values)
        loss = agent.scorer.f_loss(q_values, targets)

        if paraphraser:
            # Compute paraphrasing loss

            cos_loss = CosineEmbeddingLoss()

            # Get paraphrased observations
            states_para = [paraphraser.generate(st)[0] for st in states]  
            cmds_para = [paraphraser.generate(c)[0] for c in cmds]
            agent.scorer.state_hidden = None
            x_orig = list()
            x_para = list()
            for st, c in zip(states, cmds):
                st_emb = agent.scorer.encoder(st, no_grad=not train_lm)
                c_emb = agent.scorer.encoder(c, no_grad=not train_lm)
                x = torch.column_stack((st_emb, c_emb))

                # Get state representations for original observations
                state_output, state_hidden = agent.scorer.state_action_gru(x, agent.scorer.state_hidden)
                agent.scorer.state_hidden = state_hidden
                x_orig.append(state_hidden)

            agent.scorer.state_hidden = None
            for st_p, c_p in zip(states_para, cmds_para):
                st_emb = agent.scorer.encoder(st_p, no_grad=not train_lm)
                c_emb = agent.scorer.encoder(c_p, no_grad=not train_lm)
                x = torch.column_stack((st_emb, c_emb))

                # Get state representations for original observations
                state_output, state_hidden = agent.scorer.state_action_gru(x, agent.scorer.state_hidden)
                agent.scorer.state_hidden = state_hidden
                x_para.append(state_hidden)
            
            x_orig = torch.row_stack(x_orig).to(agent.device)
            x_para = torch.row_stack(x_para).to(agent.device)
            targets_para = torch.ones(len(x_orig)).to(agent.device)
            
            loss_para = cos_loss(x_orig, x_para, targets_para)  # Cosine loss
            loss = loss + lambda_p * loss_para  # Add paraphrasing loss
            
        loss.backward()
        agent.scorer.optimizer.step()
        # running_loss += loss.item()

        targets = [exp['r_t'] if not exp['s_t+1'] else exp['r_t'] + agent.gamma * exp['q_t+1']
                for exp in agent.experience_memory[b]]
        q_values = [exp['q_t'] for exp in agent.experience_memory[b]]
        print("Actions (%d)" % len(agent.experience_memory[b]))
        for i, a, t, q in zip(range(len(agent.experience_memory[b])), agent.experience_memory[b], targets, q_values):
            if a['r_t'] > 0:
                print("%s | r=%.2f | y=%.2f | q=%.2f (done %s) | step no. %d" % (a['a_t'], a['r_t'], t, q, a['done'], i))


def play(agent: LanguageAgent, opt, random_action=False, 
         paraphraser=None,
         perturbation=None,
         paraphrasing_loss=False,
         paraphrasing_lambda=1.0,
         save_state_vectors=False,
         **kwargs):
    """
    Makes the agent play the games.
    Args:
        agent(LanguageAwareAgent) : The agent to play the games.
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
        paraphraser(Paraphraser) : Paraphrasing model to apply (if any).
        perturbation(str) : Type of perturbation to apply, if any. Options: {'paraphrasing', 'substitute'}.
        paraphrasing_loss(bool) : Use paraphrasing loss.
        save_state_vectors(bool) : Outputs state state vectors.
        **kwargs(dict) : Extra keyword arguments.
    
    Returns:
        play_results(dict) : Results in dictionary form with columns oriented by keys and rows by list index.

    """
    filter_examine_cmd = True  # Filter command 'examine'. It is not useful to the agent.

    if random_action or opt.explore_only:
        action_type = 'random'
    else:
        action_type = 'lm'

    if perturbation == 'paraphrasing':
        paraphraser = Paraphraser()
    elif perturbation == 'substitute':
        substitute = Synset()

    if paraphrasing_loss:
        paraphraser_loss = Paraphraser()
    else:
        paraphraser_loss = None

    infos_to_request = agent.infos_to_request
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

    is_jericho_game = 'jericho' in opt.game_dir

    if is_jericho_game and opt.mode=='train':
        opt.nepisodes = opt.max_train_steps  # Maximum number of episodes possible
        # opt.max_step_per_episode = opt.max_train_steps  # Maximum number of steps per episode
        opt.max_step_per_episode = 100  # Fix steps per episode to 100

    running_steps = 0  # Initialize no. of running steps
    
    # goal_graphs = {}
    # for game_file in env.gamefiles:
    #     goal_graph = get_goal_graph(game_file)
    #     if goal_graph:
    #         game_id = game_file.split('-')[-1].split('.')[0]
    #         goal_graphs[game_id] = goal_graph
    total_games_count = len(game_file_names)
    game_identifiers, avg_moves, avg_scores, avg_norm_scores, max_poss_scores = [], [], [], [], []   

    play_results = dict()
    
    # Initialize result logger
    play_results['scores'] = list()
    play_results['norm_scores'] = list()
    play_results['moves'] = list()
    play_results['max_scores'] = list()
    play_results['game_identifiers'] = list()
    play_results['no_episodes'] = list()
    play_results['modes'] = list()
    play_results['run_nums'] = list()
    play_results['num_steps'] = list()

    if save_state_vectors:
        vec_pairs = list()

    for no_episode in (range(opt.nepisodes)):
        if not random_action:
            random.seed(no_episode)
            np.random.seed(no_episode)
            torch.manual_seed(no_episode)
            if torch.cuda.is_available():
                torch.cuda.manual_seed(no_episode)
            if is_jericho_game:
                for e in env:
                    e.seed(no_episode)
            else:
                env.seed(no_episode)
        
        agent.start_episode(opt.batch_size)
        avg_eps_moves, avg_eps_scores, avg_eps_norm_scores = [], [], []
        num_games = total_games_count
        game_max_scores = []
        game_names = []

        # Keep track of the running loss while training
        # running_loss = 0
        best_avg_score = 0
        while num_games > 0:
            if is_jericho_game:
                obs, infos = zip(*[e.reset() for e in env])  # Batch process environments
                dones = [False for _ in env]
            else:
                obs, infos = env.reset()  # Start new episode.

            if is_jericho_game:
                obs, scores, dones, infos = parse_jericho_info(obs, env, dones, infos)
            
            if perturbation == 'paraphrasing':
                obs = [paraphraser.generate(o, sentencize=True)[0] for o in obs]
            
            if opt.simp_pos:
                # Simplify observations by keeping only nouns, proper nouns and verbs
                obs = [pos_simplify(o, nlp) for o in obs]
                infos['description'] = [pos_simplify(o, nlp) for o in infos['description']]
            elif opt.simp_attention:
                obs = [attention_simplify(o, agent.state_generator) for o in obs]
                infos['description'] = [attention_simplify(o, agent.state_generator) for o in infos['description']]

            if opt.shuffle_obs:
                obs = [shuffle_obs(o, nlp) for o in obs]
                infos['description'] = [shuffle_obs(d, nlp) for d in infos['description']]

            batch_size = len(obs)
            num_games -= len(obs)
            max_scores = []
            game_ids = []
            cmd_history = [list() for _ in range(batch_size)]
            MAX_CMD_HISTORY = 20

            if not is_jericho_game:
                for b, game in enumerate(infos["game"]):
                    max_scores.append(game.max_score)
                    if "uuid" in game.metadata:
                        game_id = game.metadata["uuid"].split('-')[-1]
                        game_ids.append(game_id)
                        game_names.append(game_id)
                        game_max_scores.append(game.max_score)
            else:
                for b in range(batch_size):
                    max_scores.append(infos['max_score'][b])
                    game_ids.append(game_file_names[b])
                    game_names.append(game_file_names[b])

            
            if not game_ids:
                game_ids = range(num_games,num_games+batch_size)
                game_names.extend(game_ids)
            
            for _ in range(batch_size):
                agent.experience_memory.append(list())  # Create a separate memory for each game

            commands = ["restart"]*len(obs)
            scored_commands = [[] for b in range(batch_size)]
            scores = [0.0]*len(obs)
            dones = [False]*len(obs)
            nb_moves = [0]*len(obs)

            agent.reset_parameters(opt.batch_size)
            previous_score = [0.0] * batch_size
            for step_no in range(opt.max_step_per_episode):
                running_steps += 1
                if opt.mode=='train' and running_steps >= opt.max_train_steps:
                    break

                # if opt.mode=='train' and is_jericho_game and step_no % UPDATE_FREQ == 0:  # Time to update
                #     update_agent(agent, opt.train_lm, batch_size)
                #     for b in range(batch_size):
                #         if len(agent.experience_memory[b]) >= MAX_MEMORY_SIZE:
                #             agent.reset_memory()

                # filter look and examine actions
                if filter_examine_cmd and np.random.rand()<0.8 or opt.mode in {'test', 'valid'}:
                    for commands_ in infos["admissible_commands"]:  # [open refri, take apple from refrigeration]
                        for cmd_ in [cmd for cmd in commands_ if cmd.split()[0] in ["examine", "look", "inventory","go"]]:
                            commands_.remove(cmd_)
                nb_moves = [step + int(not done) for step, done in zip(nb_moves, dones)]

                # Choose action
                torch.cuda.empty_cache()
                commands, states, actions, q_values = agent.act(obs, scores, dones, infos, scored_commands, action_type,
                                                                choose_top_prob=opt.exploit_only,
                                                                mode="train", episode_no=no_episode)
                
               # Perform action
                if is_jericho_game:
                    commands = [cmd if not dn else '' for cmd in commands  for cmd, dn in zip(commands, dones)]

                    obs, scores, dones, infos = zip(*[e.step(commands[b]) for b, e in enumerate(env)])
                    obs, scores, dones, infos = parse_jericho_info(obs, env, dones, infos)
                    for b in range(batch_size):
                        if opt.verbose:
                            print("Step: ", commands[b])
                            # obs_, scores_, dones_, infos_ = env.step(commands[b])
                        if commands[b] == '':  # Nothing to do, just finish
                            dones[b] = True
                else:
                    obs, scores, dones, infos = env.step(commands)
                
                if opt.simp_pos:
                    # Simplify observations by keeping only nouns, proper nouns and verbs

                    if opt.verbose:
                        with open("obs_simplified.txt", "a") as fout:
                            print("==="*10, file=fout)
                            print("ORIGINAL", file=fout)
                            # print(obs[0], file=fout)
                            print(infos['description'][0], file=fout)
                        
                    obs = [pos_simplify(o, nlp) for o in obs]
                    infos['description'] = [pos_simplify(o, nlp) for o in infos['description']]

                    if opt.verbose:
                        with open("obs_simplified.txt", "a") as fout:
                            print("---"*5, file=fout)
                            print("SIMPLIFIED", file=fout)
                            # print(obs[0], file=fout)
                            print(infos['description'][0], file=fout)
                
                elif opt.simp_attention:
                    obs = [attention_simplify(o, agent.state_generator) for o in obs]
                    infos['description'] = [attention_simplify(o, agent.state_generator) for o in infos['description']]

                if opt.shuffle_obs:
                    obs = [shuffle_obs(o, nlp) for o in obs]
                    infos['description'] = [shuffle_obs(d, nlp) for d in infos['description']]

                    print("*****", obs)

                if opt.save_attentions:
                    with open("att_weights.txt", "a") as fout:
                        tokens, att = get_tokens_and_attentions(infos['description'][0], agent.state_generator)
                        print(tokens, file=fout)
                        print(att, file=fout)

                # Check to see if agent is repeating itself indefinitely by sending the same command over and over.
                # If more than MAX_CMD_HISTORY repeats of the same cmd are sent, end the game.
                for b in range(batch_size):
                    cmd_history[b].append(commands[b])
                    if len(cmd_history[b]) > MAX_CMD_HISTORY:  # Remove first command of the list
                        cmd_history[b].pop(0)  # Less efficient than deque but this list is usually very small
                    # if len(cmd_history[b]) >= MAX_CMD_HISTORY and len(set(cmd_history[b])) <= MAX_CMD_HISTORY//5:  # Only one command in the list
                    #     dones[b] = True
                    #     continue
                
                if perturbation == 'paraphrasing':

                    if save_state_vectors:
                        vec_before = agent.get_state_vectors(obs, commands)
                    obs = [paraphraser.generate(o, sentencize=True)[1] for o in obs]
                    infos["description"] = [paraphraser.generate(o, sentencize=True)[1] for o in infos["description"]]
                    commands = [[paraphraser.generate(cmd, sentencize=True)[1] for cmd in cmds] for cmds in commands]
                    
                    if save_state_vectors:
                        vec_after = agent.get_state_vectors(obs, commands)
                elif perturbation == "substitute":
                    # Find substitutes to replace the entities in the observation
                    # print("=== BEFORE")
                    # print(infos['description'])
                    # print(obs)
                    
                    if save_state_vectors:
                        vec_before = agent.get_state_vectors(obs, commands)
                    
                    if is_jericho_game:
                        docs_descr = nlp.pipe(infos['description'])
                        docs_obs = nlp.pipe(obs)
                        entities = list()
                        for d_o, d_d in zip(docs_obs, docs_descr):
                            ents = [nc.text for nc in d_o.noun_chunks] + [nc.text for nc in d_d.noun_chunks]
                            entities.append(ents)
                        infos['entities'] = entities

                    obs = [substitute.substitute_entities(o, ents) 
                                                          for o, ents in zip(obs, infos['entities'])]
                    infos['description'] = [substitute.substitute_entities(d, ents) 
                                                                            for d, ents in zip(infos['description'], infos['entities'])]
                    
                    commands = [[substitute.substitute_entities(cmd, ents) for cmd, ents in zip(cmds, infos['entities'])] for cmds in commands]
                    if save_state_vectors:
                        vec_after = agent.get_state_vectors(obs, commands)
                    # print("=== AFTER")
                    # print(infos['description'])
                    # print(obs)
                if save_state_vectors:
                    vec_pairs.append((vec_before, vec_after))
                if opt.verbose:
                    try:
                        print("---"*10)
                        print(">>> Step: %d | Episode: %d | Run no.: %d | Steps (total): %d | Last-100 avg: %.1f | Max: %d" \
                                % (step_no, no_episode, opt.run_no, running_steps, \
                                    np.mean(play_results['scores'][-100:]) if len(play_results['scores'][-100:])>0 else 0, \
                                    np.max(play_results['scores']) if len(play_results['scores'])>0 else 0))
                        print("batch)\t")
                        for b in range(batch_size):
                            print("%d)\t Action: %s | Score: %d | Steps: %d | Eps: %.2f | Done: %s" % (b, commands[b], scores[b], nb_moves[b], agent.epsilon, dones[b]))
                            print(obs[b][:30], end='...\n')
                            print(infos['description'][b][:300], end='...\n')
                            print("Cmd history", cmd_history[b])
                            print("Possible actions:", infos['admissible_commands'][b])
                    except Exception as e:
                        print("Log error", e)
                        
                if opt.mode == 'train':
                    # Makes tuple with current action/reward
                    for b in range(batch_size):
                        # Tuple has shape (s_t, a_t, r_t, s_{t+1}, a_{t+1}, r_{t+1}, done)
                        # Where `done` indicates if the state is terminal.
                        # Keep the last two fields as `None` until next step.

                        if step_no > 0 and agent.experience_memory[b][-1]['done']:
                            # This game is done, do not update experience memory
                            continue
        
                        exp_dict = {
                            's_t': states[b],
                            'a_t': commands[b],
                            'r_t': scores[b] - previous_score[b],
                            'q_t': q_values[b],
                            's_t+1': None,
                            'a_t+1': None,
                            'q_t+1': 0,
                            'done': dones[b]
                        }
                        if infos["won"][b]:
                            exp_dict['r_t'] += 100
                        # elif infos['lost'][b]:
                        #     exp_dict['r_t'] -= 100
                        agent.experience_memory[b].append(exp_dict)
                        previous_score[b] = scores[b]

                        if step_no > 0:  
                            # Update previous step with current values
                            agent.experience_memory[b][step_no-1]['s_t+1'] = states[b]
                            agent.experience_memory[b][step_no-1]['a_t+1'] = commands[b]
                            agent.experience_memory[b][step_no-1]['q_t+1'] = q_values[b]
                
                if all(dones):
                    break
                if step_no == opt.max_step_per_episode - 1:
                    dones = [True for _ in dones]
                
                # if len(cmd_history[0]) >= MAX_CMD_HISTORY and len(set(cmd_history[0])) <= MAX_CMD_HISTORY//5:  # Only one command in the list
                #     dones[0] = True
                   

            # Train agent over episodes
            # if not random_action  #  and agent.scorer_type not in {'lm-only', 'mc', 'nsp'}:  # Skip training if random action is selected
            if opt.mode == 'train':
                if opt.verbose:
                    print("Training...")
                update_agent(agent, opt.train_lm, batch_size, paraphraser=paraphraser_loss)
                agent.reset_memory()

            agent.scorer.reset_hidden(batch_size)
            agent.act(obs, scores, dones, infos, scored_commands, action_type)  # Let the agent know the game is done.
            if opt.verbose:
                print(".", end="")
            avg_eps_moves.extend(nb_moves)
            avg_eps_scores.extend(scores)
            avg_eps_norm_scores.extend([score/max_score for score, max_score in zip(scores, max_scores)])

            play_results = update_results(play_results, scores, nb_moves, max_scores,
                                          game_names, opt.mode, no_episode, opt.run_no, running_steps)

            if np.mean(scores) > best_avg_score:
                # Found new best, save model
                best_avg_score = np.mean(scores)
                # Save best model found in training
                if opt.mode == 'train':
                    try:
                        torch.save(agent.model.state_dict(), "%s_best.pt" % opt.results_filename.replace("results/", "saved_models/"))
                        if opt.train_lm:
                            if opt.use_lora:
                                    # lora_dest = getUniqueFileHandler(opt.results_filename.replace("results/", "saved_models/"), ext='.lora')
                                    lora_dest = opt.results_filename.replace("results/", "saved_models/")
                                    lora_dest = "%s_best.lora" % lora_dest 
                                    agent.state_generator.encoder.save(lora_dest)
                            else:
                                torch.save(agent.state_generator.encoder.model.state_dict(), "%s_best.lm.pt" % opt.results_filename.replace("results/", "saved_models/"))
                    except Exception as e:
                        print("Error saving best agent", e)

        if opt.verbose:
            print("*", end="")

        # if opt.mode == 'train':
            # print("+ Episode %d | Loss: %f | Epsilon: %.4f" 
            #         % (no_episode, running_loss/batch_size, agent.epsilon))

        # Check if it is time to evaluate
        if no_episode % opt.eval_frequency == 0 or no_episode >= opt.nepisodes - 1:
            if opt.mode == 'train' and opt.train_and_test:
                # Run valid and test evaluations
                prev_epsilon = agent.epsilon
                agent.epsilon = 0  # zero epsilon for evaluation
                for env_eval, mode_eval in zip([env_valid, env_test], ['valid', 'test']):
                    print("- Begin episode eval:", mode_eval)
                    if is_jericho_game:
                        obs, infos = zip(*[e.reset() for e in env])
                        dones = [False for _ in env]
                        obs, scores, dones, infos = parse_jericho_info(obs, env, dones, infos)
                    else:
                        obs, infos = env_eval.reset()  # Start episode (eval)


                    max_scores_eval = list()
                    game_ids_eval = list()
                    if not is_jericho_game:
                        for b, game in enumerate(infos["game"]):
                            max_scores_eval.append(game.max_score)
                            if "uuid" in game.metadata:
                                game_id = game.metadata["uuid"].split('-')[-1]
                                game_ids_eval.append(game_id)
                    else:
                        max_scores.append(infos['max_score'][0])
                        game_ids.append(game_file_names[0])
                        game_names.append(game_file_names[0])
                    # Reset lists
                    scores = [0.0]*len(obs)
                    dones = [False]*len(obs)
                    nb_moves = [0]*len(obs)   
                    for step_no in range(opt.max_eval_steps):
                        # filter look and examine actions
                        if filter_examine_cmd and np.random.rand()<0.8:
                            for commands_ in infos["admissible_commands"]:  # [open refri, take apple from refrigeration]
                                for cmd_ in [cmd for cmd in commands_ if cmd.split()[0] in ["examine", "look", "inventory","go"]]:
                                    commands_.remove(cmd_)
                        nb_moves = [step + int(not done) for step, done in zip(nb_moves, dones)]

                        # Choose action
                        torch.cuda.empty_cache()
                        commands, states, actions, q_values = agent.act(obs, scores, dones, infos, scored_commands, "lm",
                                                                        choose_top_prob=True,
                                                                        mode=mode_eval, episode_no=no_episode)
                        # Perform action
                        # obs, scores, dones, infos = env_eval.step(commands)
                        if is_jericho_game:
                            # obs, scores, dones, infos = env_eval.step(commands[0])
                            obs, scores, dones, infos = zip(*[e.step(commands[b]) for b, e in enumerate(env)])
                            obs, scores, dones, infos = parse_jericho_info(obs, env, dones, infos)
                        else:
                            obs, scores, dones, infos = env_eval.step(commands)
                        
                        if opt.simp_pos:
                            # Simplify observations by keeping only nouns, proper nouns and verbs
                            obs = [pos_simplify(o, nlp) for o in obs]
                            infos['description'] = [pos_simplify(o, nlp) for o in infos['description']]

                        elif opt.simp_attention:
                            obs = [attention_simplify(o, agent.state_generator) for o in obs]
                            infos['description'] = [attention_simplify(o, agent.state_generator) for o in infos['description']]

                        if opt.shuffle_obs:
                            obs = [shuffle_obs(o, nlp) for o in obs]
                            infos['description'] = [shuffle_obs(d, nlp) for d in infos['description']]

                        if all(dones):
                            break
                        if step_no == opt.max_eval_steps - 1:
                            dones = [True for _ in dones]
                            
                    play_results = update_results(play_results, scores, nb_moves, max_scores_eval,
                                game_ids_eval, mode_eval, no_episode, opt.run_no, running_steps)

                agent.epsilon = prev_epsilon  # restore epsilon

        agent.end_episode()
        
        if opt.verbose:
            print("==="*10)
            print("   Episode: %d finished." % no_episode)
            print("   Score: %d | Last-100 avg: %.1f/%.2f | Max score: %d" \
                    % (play_results['scores'][-1], np.mean(play_results['scores'][-100:]), \
                        np.mean(play_results['norm_scores'][-100:]), np.max(play_results['scores'])))
            print("==="*10)

        # # Apply eps decay.
        # if opt.exp_decay:
        #     agent.epsilon = agent.init_epsilon**(no_episode/opt.nepisodes)
        # else:
        #     agent.epsilon = agent.epsilon - agent.epsilon*agent.e_decay  # reduce epsilon
        if agent.init_epsilon > 0:
            agent.epsilon = agent.init_epsilon**(no_episode/opt.nepisodes)

        
        game_identifiers.append(game_names)
        avg_moves.append(avg_eps_moves) # episode x # games
        avg_scores.append(avg_eps_scores)
        avg_norm_scores.append(avg_eps_norm_scores)
        max_poss_scores.append(game_max_scores)
        if (no_episode + 1) % 50 == 0:
            pass

        if running_steps >= opt.max_train_steps:
            break

    # game_identifiers = np.array(game_identifiers)
    avg_moves = np.array(avg_moves)
    avg_scores = np.array(avg_scores)
    avg_norm_scores = np.array(avg_norm_scores)
    max_poss_scores = np.array(max_poss_scores)

    # if opt.verbose:
    #     idx = np.apply_along_axis(np.argsort, axis=1, arr=game_identifiers)
    #     game_avg_moves = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_moves))), axis=0)
    #     game_norm_scores = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_norm_scores))), axis=0)
    #     game_avg_scores = np.mean(np.array(list(map(lambda x, y: y[x], idx, avg_scores))), axis=0)

    #     msg = "\nGame Stats:\n-----------\n" + "\n".join(
    #         "  Game_#{} = Score: {:5.2f} Norm_Score: {:5.2f} Moves: {:5.2f}/{}".format(game_no,avg_score,
    #                                                                                         norm_score, avg_move,
    #                                                                                         opt.max_step_per_episode)
    #         for game_no, (norm_score, avg_score, avg_move) in
    #         enumerate(zip(game_norm_scores, game_avg_scores, game_avg_moves)))

    #     print(msg)

    #     total_avg_moves = np.mean(game_avg_moves)
    #     total_avg_scores = np.mean(game_avg_scores)
    #     total_norm_scores = np.mean(game_norm_scores)
    #     msg = opt.mode+" stats: avg. score: {:4.2f}; norm. avg. score: {:4.2f}; avg. steps: {:5.2f}; \n"
    #     print(msg.format(total_avg_scores, total_norm_scores,total_avg_moves))


    if save_state_vectors:
        if not os.path.exists("results/state_vectors"):
            os.makedirs("results/state_vectors")
        with open("results/state_vectors/%s_%s.pkl" % (agent.encoder_type, perturbation), "wb") as fout:
            pickle.dump(vec_pairs, fout)

    if opt.verbose:
        print("\n Play finished. ----------")

    return play_results


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    # Agent settings
    parser.add_argument("--emb_type", "--lm", 
                        choices=["sbert", "fasttext", "wikipedia2vec", "hash",
                        'roberta', 'minilm', 'mpnet', 'bert', 'albert', 't5', 
                        'xlnet', 'simple', 'amr', 'amr-lm', 'graph', 'graph-lm',
                        'roberta-lora'],
                        default="sbert",
                        help="Name of the embedding type to use.")
    parser.add_argument("--use_lora", action="store_true", help="Uses Low-Rank Adaptation model")
    parser.add_argument("--train_lm", action="store_true", 
                        help="Trains/fine-tunes the language model in the RL training.")
    
    # Gameplay settings    
    parser.add_argument("--explore_only", action="store_true", help="Only explore when training (choose a random action).")
    parser.add_argument("--exploit_only", action="store_true", help="Only exploit when training (choose the top prob. action).")
    parser.add_argument("--default_pooling", choices=['mean', 'weighted_mean'], default='mean',
                        help='The pooling strategy to be used by the language model (if applicable).')
    parser.add_argument("--simp_attention", action="store_true", help="Simplify observation by selecting high attention words.")
    parser.add_argument("--simp_pos", action="store_true", help="Simplify observation by selecting relevant POS tags.")
    parser.add_argument("--shuffle_obs", action="store_true", help="Shuffle observation words.")
    parser.add_argument("--perturbation", default=None, choices=["paraphrasing", "substitute"], 
                        help="Apply perturbation to observations.")
    parser.add_argument("--paraphrasing_loss", action="store_true", help="Use paraphrasing loss for training model")
    parser.add_argument("--paraphrasing_lambda", type=float, default=1.0, help="Paraphrasing loss lambda.")
    parser.add_argument("--paraphrasing", action="store_true", help="Use paraphrasing perturbation.")
    parser.add_argument("--save_attentions", action="store_true", help="Save attention weights of observations (for debugging purposes).")
    parser.add_argument("--scorer_type", default="lm-encoder", choices=['lm-encoder', 'lm-only', 'mc', 'nsp'],
                        help="Type of scorer to use.")
    parser.add_argument("--nruns", type=int, default=5, help="No. of runs.")
    parser.add_argument('--runid', type=int, default=0)
    parser.add_argument("--game_name", dest="game_name", type=str, 
                        help="Name of the game file to play.")
    parser.add_argument('--results_dir', default='./results', help='Path to the results files')    
    parser.add_argument("--model-type", dest="model_type", type=str, default="simple",
                        help="Model type")
    parser.add_argument("--episodes", type=int, default=100, help="No. of episodes.")
    parser.add_argument("--gamma", type=float, default=0.9, help="Discount factor.")
    parser.add_argument("--lr", type=float, default=1e-4, help="Learning rate of the neural network optimizer.")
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
    parser.add_argument("--epsilon_decay", type=float, default=0.25, help="How much to decay epsilon.")
    parser.add_argument("--exp_decay", action="store_true", help="Apply exponential decay to epsilon.")
    parser.add_argument('--batch_size', type=int, default='1', help='Number of the games per batch')    
    parser.add_argument('--difficulty_level', default='',
                        help='difficulty level of the games')
    parser.add_argument("--random_action", action="store_true", 
                        help="The agent chooses actions at random.")
    parser.add_argument('--no_train_episodes', type=int, default=100)
    parser.add_argument('--no_eval_episodes', type=int, default=5)
    parser.add_argument('--train_max_step_per_episode', type=int, default=50)
    parser.add_argument('--max_train_steps', type=int, default=100000)
    parser.add_argument("--max_eval_steps", type=int, default=100)
    parser.add_argument('--eval_max_step_per_episode', type=int, default=50)
    parser.add_argument("--pretrained_model", default=None, type=str, help="Load pretrained model before running (for resuming training).")
    parser.add_argument('--verbose', action='store_true', default=False)

    opt = parser.parse_args()

    # === Read params
    episodes = opt.episodes
    emb_type = opt.emb_type
    game_name = opt.game_name
    model_type = opt.model_type
    random_action = opt.random_action

    # Prepare output filename
    output_file = "%s_%s_%d_runs_%d_episodes_%d_hsize_%.2f_eps_%s_%d_runId_%d_steps_%.2fgamma_%.4flr" \
                    % ("%s+%s+%s" % 
                      (opt.emb_type, opt.scorer_type, 'fine_tuning' if opt.train_lm else 'no_tuning'), 
                       opt.game_dir.split('/')[-1], opt.nruns, 
                       opt.no_train_episodes, opt.hist_scmds_size, opt.egreedy_epsilon,
                       opt.difficulty_level, opt.runid, opt.train_max_step_per_episode, opt.gamma, opt.lr)

    if "jericho" in opt.game_dir:
        output_file += "_%s" % opt.game_name
    if opt.explore_only:
        output_file += "_explore"
    elif opt.exploit_only:
        output_file += "_exploit"
    
    opt.results_filename = os.path.join(opt.results_dir, output_file)
    print("\n * Output file", opt.results_filename)

    # Output dir guard
    if not os.path.exists(opt.results_dir):
        os.makedirs(opt.results_dir)
    if not os.path.exists("saved_models"):
        os.makedirs("saved_models")

    # Toggle training mode
    opt.mode = "train"
    opt.nepisodes = opt.no_train_episodes  # for training
    opt.max_step_per_episode=opt.train_max_step_per_episode

    if opt.paraphrasing:
        paraphraser = Paraphraser()
    else:
        paraphraser = None

    print("Running on device", device)

    # Set initial seeds
    random.seed(opt.seed)
    np.random.seed(opt.seed)
    torch.manual_seed(opt.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(opt.seed)

    fout = getUniqueFileHandler(opt.results_filename)
    fout.close()
    fout_name = fout.name
    result_dataframe = None
    for r_i in range(0, opt.nruns):

        print("---")
        print("RUN #%d" % r_i)
        opt.mode = 'train'
        opt.nepisodes = opt.no_train_episodes  # for training
        opt.run_no = r_i
        t0 = time()

        if opt.pretrained_model:
            model_weights = torch.load(opt.pretrained_model, map_location=opt.device)
        else:
            model_weights = None
        agent = LanguageAgent(seed=opt.seed, encoder_type=emb_type, device=opt.device,
                              scorer_type=opt.scorer_type, egreedy_epsilon=opt.egreedy_epsilon,
                              e_decay=opt.epsilon_decay, train_lm=opt.train_lm,
                              lr=opt.lr,
                              gamma=opt.gamma,
                              paraphraser=paraphraser, pre_trained_weights=model_weights)
        agent.train()
        play_results = play(agent, opt, random_action=random_action, perturbation=opt.perturbation,
                            paraphrasing_loss=opt.paraphrasing_loss, paraphrasing_lambda=opt.paraphrasing_lambda)
        play_results = pd.DataFrame(play_results)
        if result_dataframe is None:
            result_dataframe = pd.DataFrame(play_results)
        else:
            result_dataframe = pd.concat((result_dataframe, play_results))
        
        print("> Trained in %.2f secs" % (time() - t0))

        with open(fout_name, "wb") as fout:
            pickle.dump(result_dataframe, fout)

        # save agent
        if opt.mode == 'train':
            try:
                torch.save(agent.model.state_dict(), getUniqueFileHandler(opt.results_filename.replace("results/", "saved_models/"), ext='.pt'))
                if opt.train_lm:
                    if opt.use_lora:
                        lora_dest = opt.results_filename.replace("results/", "saved_models/")
                        lora_dest = "%s.lora" % lora_dest                         
                        print("saving LoRA to", lora_dest)

                        agent.state_generator.encoder.save(lora_dest)
                    else:
                        torch.save(agent.state_generator.encoder.model.state_dict(), getUniqueFileHandler(opt.results_filename.replace("results/", "saved_models/"), ext='.lm.pt'))
            except Exception as e:
                print("Error saving model", e)

        # if not opt.train_and_test:
        #     for split in ["test", "valid"]:
        #         print(f"Testing on {split} games...")
        #         agent.test(opt.batch_size)
        #         opt.mode = split
        #         opt.nepisodes = opt.no_eval_episodes  # for testing
        #         opt.max_step_per_episode = opt.eval_max_step_per_episode
        #         starttime = time()
        #         play_results = play(agent, opt, random_action=random_action)
        #         print("> Tested in {:.2f} secs".format(time() - starttime))
    fout.close()