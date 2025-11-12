import os
from time import time
import torch
import pickle
import argparse
from agent import LanguageAgent
from language_aware_agent import play, load_game_env, parse_jericho_info
import pandas as pd
import numpy as np


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument('--game_dir', default='./games/jericho/', 
                        help='Location of the game e.g ./games/testbed')
    parser.add_argument("--game_name", dest="game_name", type=str, default='zork1.z5',
                        help="Name of the game file to play. E.g.: *.ulx or *.z5.")
    parser.add_argument("--runid", default=0, type=int, help="Run ID.")
    parser.add_argument("--random_action", action="store_true", help="Agent performs random actions.")
    parser.add_argument('--batch_size', type=int, default=1, help="Size of game batch.")
    parser.add_argument("--no_eval_episodes", type=int, default=5, help="Number of evaluation episodes.")
    parser.add_argument('--train_and_test', action='store_true', help="Performs testing immediately after training an episode.")
    parser.add_argument("--eval_frequency", type=int, default=1,
                        help="How often to evaluate trained models (1 for every episode, 10 for every 10 episodes, etc.).")
    parser.add_argument("--eval_max_step_per_episode", type=int, default=50, help="Max steps.")
    parser.add_argument("--verbose", action="store_true", help="Run in verbose mode.")
    parser.add_argument('--training_size', type=int, choices=[0, 1, 10, 20, 100], default=0,
                        help='Number of available games. Use 0 for all the games in the folder.')
    parser.add_argument("--perturbation", default="paraphrasing", choices=["paraphrasing", "substitute", "none"], 
                        help="Apply perturbation to observations.")
    parser.add_argument("--save_state_vectors", action="store_true", help="Outputs the original and paraphrased state vectors.")
    parser.add_argument("--device", type=str, default=device,
                            help="CUDA device")
    parser.add_argument('--hist_scmds_size', type=int, default=3, help='Number of recent scored command history to use')    
    parser.add_argument('--egreedy_epsilon', type=float, default=0.0, help="Epsilon for the e-greedy exploration")
    parser.add_argument("--epsilon_decay", type=float, default=0.25, help="How much to decay epsilon.")
    parser.add_argument("--exp_decay", action="store_true", help="Apply exponential decay to epsilon.")
    parser.add_argument('--difficulty_level', default='',
                        help='difficulty level of the games')
    parser.add_argument('--no_train_episodes', type=int, default=100)
    parser.add_argument('--train_max_step_per_episode', type=int, default=50)
    parser.add_argument('--max_train_steps', type=int, default=1e5)
    parser.add_argument("--max_eval_steps", type=int, default=100)
    
    opt = parser.parse_args()

    opt.nepisodes = opt.no_train_episodes  # for training
    opt.max_step_per_episode=opt.train_max_step_per_episode

    emb_type = 'roberta'
    opt.mode = 'test'
    agent = LanguageAgent(seed=opt.runid, encoder_type=emb_type, device=opt.device)

    env, game_file_names = load_game_env(opt, agent.infos_to_request)

    no_episode = 1

    walkthrough_actions = env[0].get_walkthrough()

    obs, infos = env[0].reset()

    world_objects = [obj.name for obj in env[0].get_world_objects()]
    objects_seen = set()

    scores = 0
    total_score = 0

    observations = list()
    actions = list()
    for step_no, step in enumerate(walkthrough_actions):
        # print(obs, infos)
        # location_zobj = env.get_player_location()
        # print("Location:", location_zobj)
        # objects_seen.add(location_zobj.name.lower())

        # child = location_zobj.child
        # while env.get_object(child) is not None:
        #     zobj = env.get_object(child)
        #     print("    Child", zobj)
        #     objects_seen.add(env.get_object(child).name.lower())
        #     child = env.get_object(child).sibling

        valid_actions = env[0].get_valid_actions()
        if step.lower() not in valid_actions:
            print("**warning", step, "not in valid actions")
            print(valid_actions)
            input()
        else:
            print(step, "in valid actions")

        print("Step: %d -- Score: %3d -- next action: %s" % (step_no, total_score, step))        
        inventory_zobj = env[0].get_inventory()
        for obj in inventory_zobj:
            objects_seen.add(obj.name.lower())
        # print("   Child", location_zobj.child, env.get_object(location_zobj.child))

        obs, scores, dones, infos = env[0].step(step)
        # obs, scores, dones, infos = env[0].step('look')
        observations.append((step_no, obs))
        total_score = np.byte(total_score + scores)

    print("-- Seen")
    
    objects = list()
    for t in sorted(objects_seen):
        objects.append([t])
    
    print(objects)

    obs_file = "walkthrough-"+opt.game_name.replace("z5", "txt")
    with open(obs_file, "wb") as fout:
        pickle.dump(observations, fout)
