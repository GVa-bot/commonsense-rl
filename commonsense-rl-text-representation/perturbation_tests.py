"""
Perform robustness test of pre-trained agents against perturbated inputs.
"""
import os
from time import time
import torch
import pickle
import argparse
from agent import LanguageAgent
from language_aware_agent import play
import pandas as pd
import re

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def load_agent(model_path, lm=None, device=device, input_lm=False, seed=42):
    """
    Load agent from a pre-trained model path.
    The LM encoder is inferred from `model_path` but it can also be passed directly through `lm`.

    Args:
        model_path(str) : Path to saved model state_dict.
        lm(str) : The name of the LM encoder.
        lm_path(bool) : Search for LM weights. Default: search by replacing '.pt' with '.lm.pt' in `model_path`.

    Returns:
        agent(agent.LanguageAgent) : The loaded agent.
    """

    if lm is None:
        lm = os.path.basename(model_path).split("+")[0]
    
    model_weights = torch.load(model_path, map_location=device)
    hidden_size = model_weights['output_layer.weight'].shape[1]
    agent = LanguageAgent(seed=seed, encoder_type=lm, device=device, 
                            pre_trained_weights=model_weights,
                            scorer_hidden_size=hidden_size)


    if input_lm:
        lm_path = model_path.replace('.pt', '.lm.pt')
        lm_weights = torch.load(lm_path, map_location=device)
        agent.state_generator.encoder.model.load_state_dict(lm_weights)

    return agent

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_model", type=str, help="Path to the input agent model weights.")
    parser.add_argument("--input_lm", action='store_true', help='Seach for LM weights by replacing `.pt` with `.lm.pt`')
    parser.add_argument('--game_dir', default='./games/iqa/', 
                        help='Location of the game e.g ./games/testbed')
    parser.add_argument("--game_name", dest="game_name", type=str, default="auto",
                        help="Name of the game file to play. E.g.: *.ulx or *.z5. - use 'auto' to detect game name")
    parser.add_argument('--difficulty_level', default='',
                        help='difficulty level of the games')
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
    parser.add_argument("--perturbation", default="none", choices=["paraphrasing", "substitute", "none"], 
                        help="Apply perturbation to observations.")
    parser.add_argument("--simp_attention", action="store_true", help="Simplify observation by selecting high attention words.")
    parser.add_argument("--simp_pos", action="store_true", help="Simplify observation by selecting relevant POS tags.")
    parser.add_argument("--shuffle_obs", action="store_true", help="Shuffle observation words.")
    parser.add_argument("--explore_only", action="store_true")
    parser.add_argument("--exploit_only", action="store_true")
    parser.add_argument("--save_attentions", action="store_true")
    parser.add_argument('--seed', type=int, default=42, help='Random seed')
    parser.add_argument('--max_train_steps', type=int, default=10000, help='Here we only steps to test. How many steps to test on?')
    parser.add_argument("--save_state_vectors", action="store_true", help="Outputs the original and paraphrased state vectors.")
    parser.add_argument("--device", type=str, default=device,
                            help="CUDA device")
    parser.add_argument("--output_dir", default="results/perturbation_tests/", type=str, help="Output path.")

    opt = parser.parse_args()

    if not os.path.exists(opt.output_dir):
        os.makedirs(opt.output_dir)
    
    is_jericho_game = 'jericho' in opt.game_dir
    
    f_path, f_ext = opt.input_model.rsplit('.', 1)
    f_path += "_" + opt.perturbation
    if opt.simp_pos:
        f_path += "_simp-pos"
    if opt.simp_attention:
        f_path += "_simp-attention"
    if opt.shuffle_obs:
        f_path += "shuffle-obs"

    if opt.game_name == 'auto':
        # Auto detect game name from model's name
        opt.game_name = re.search("[a-zA-Z0-9]+\.(z5|z3)", opt.input_model).group(0)

    game_name = opt.game_name.split(".")[0]
    output_file = f_path + "_" + game_name + ".pkl"

    if opt.perturbation == "none":
        opt.perturbation = None

    if opt.difficulty_level == '':
        # Infer difficulty level
        opt.difficulty_level = re.search('(easy|medium|hard|jericho)', opt.input_model).group(0)


    output_file = os.path.basename(output_file)
    output_path = os.path.join(opt.output_dir, output_file)

    opt.run_no = opt.runid
    agent = load_agent(opt.input_model, input_lm=opt.input_lm, seed=opt.seed)

    result_dataframe = None

    if is_jericho_game:
        splits = ['test']
    else:
        splits = ['test', 'valid']

    torch.manual_seed(opt.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(opt.seed)

    for split in splits:
        print(f"Testing on {split} games...")
        agent.test(opt.batch_size)
        opt.mode = split
        opt.nepisodes = opt.no_eval_episodes  # for testing
        opt.max_step_per_episode = opt.eval_max_step_per_episode
        starttime = time()
        play_results = play(agent, opt, random_action=opt.random_action, 
                            perturbation=opt.perturbation,
                            save_state_vectors=opt.save_state_vectors
                            )
        print("> Tested in {:.2f} secs".format(time() - starttime))

        play_results = pd.DataFrame(play_results)
        if result_dataframe is None:
            result_dataframe = pd.DataFrame(play_results)
        else:
            result_dataframe = pd.concat((result_dataframe, play_results))
        
        with open(output_path, "wb") as fout:
            pickle.dump(result_dataframe, fout)


if __name__ == "__main__":
    main()