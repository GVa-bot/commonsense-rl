import argparse
import numpy as np
import random
import csv
from time import time
import torch
import pickle
import agent
from utils import extractor
from utils.generic import getUniqueFileHandler
from utils.kg import construct_kg, load_manual_graphs, RelationExtractor
from utils.textworld_utils import get_goal_graph
from utils.nlp import Tokenizer
from games import dataset

# import yappi

# If using CUDA_VISIBLE_DEVICES=1 [nohup] python modified _agent in the script
'''
def get_freer_gpu():
    os.system('nvidia-smi -q -d Memory |grep -A4 GPU|grep Free >tmp')
    memory_available = [int(x.split()[2]) for x in open('tmp', 'r').readlines()]
    print('Selecting the free gpu cuda: '+ str(np.argmax(memory_available))+' ... ')
    return np.argmax(memory_available)

# If automatic or manual selection of free gpu
free_gpu_id = 1
device_id = "cpu"
if torch.cuda.is_available():
    # free_gpu_id = get_freer_gpu()
    device_id = "cuda:"+str(free_gpu_id)
    torch.cuda.set_device(free_gpu_id)
opt.device = torch.device(device_id)
'''

# If using CUDA_VISIBLE_DEVICES=1 [nohup] python modified _agent in the script
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def play(agent, opt, random_action=False):
    # game_dir, game_name=None, max_step=50, nb_episodes=10, verbose=True, run_no=1, difficulty_level=1,
    #      training_size=1, batch_size=1, seed=42, random_action=False, log_file_loc=None, graph_mode="full"):
    filter_examine_cmd = False
    action_type = None
    if random_action:
        action_type = 'random'
    if 'lm' in opt.agent_type:
        action_type = 'lm'
        filter_examine_cmd = True
    if opt.agent_type == 'oracle':
        action_type = 'oracle'
    infos_to_request = agent.infos_to_request
    infos_to_request.max_score = True  # Needed to normalize the scores.
    train_size = "_" + str(opt.training_size) if opt.training_size in [1,10, 20,100] else ""
    game_folder = opt.mode + train_size if opt.mode == "train" else opt.mode
    game_path = opt.game_dir + "/" + (
        str(opt.difficulty_level) + "/" + game_folder if opt.difficulty_level != '' else opt.game_dir + "/" + game_folder)
    manual_world_graphs = {}
    if opt.graph_emb_type and 'world' in opt.graph_type:
        print("Loading Knowledge Graph ... ", end='') # Using a subgraph to avoid memory big consumption
        agent.kg_graph, _, _= construct_kg(game_path + '/conceptnet_subgraph.txt')
        print(' DONE')
        # If manual graph load
        print("Loading Manual World Graphs ... ", end='')
        manual_world_graphs = load_manual_graphs(game_path)

    if opt.game_name:
        game_path = game_path + "/"+ opt.game_name

    env, game_file_names = dataset.get_game_env(game_path, infos_to_request, opt.max_step_per_episode, opt.batch_size,
                                                opt.mode, opt.verbose)
    # Get Goals as graphs
    goal_graphs = {}
    for game_file in env.gamefiles:
        goal_graph = get_goal_graph(game_file)
        if goal_graph:
            game_id = game_file.split('-')[-1].split('.')[0]
            goal_graphs[game_id] = goal_graph

    # Collect some statistics: nb_steps, final reward.
    total_games_count = len(game_file_names)
    game_identifiers, avg_moves, avg_scores, avg_norm_scores, max_poss_scores = [], [], [], [], []

    for no_episode in (range(opt.nepisodes)):
        if not random_action:
            random.seed(no_episode)
            np.random.seed(no_episode)
            torch.manual_seed(no_episode)
            if torch.cuda.is_available():
                torch.cuda.manual_seed(no_episode)
            env.seed(no_episode)

        agent.start_episode(opt.batch_size)
        avg_eps_moves, avg_eps_scores, avg_eps_norm_scores = [], [], []
        num_games = total_games_count
        game_max_scores = []
        game_names = []
        while num_games > 0:
            obs, infos = env.reset()  # Start new episode.
            # if opt.mode == "train":
            #     agent.train(opt.batch_size)
            # command templates from infos[game][0]['command_templaes']
            # cmds = generate_commands(obs, inventory, graphs, entities, verbs)
            # filter look and examine actions
            # if filter_examine_cmd:
            #     for commands_ in infos["admissible_commands"]: # [open refri, take apple from refrigeration]
            #         for cmd_ in [cmd for cmd in commands_ if
            #                      cmd != "examine cookbook" and cmd.split()[0] in ["examine","look"]]:
            #             commands_.remove(cmd_)

            batch_size = len(obs)
            num_games -= len(obs)
            game_goal_graphs = [None] * batch_size
            max_scores = []
            game_ids = []
            game_manual_world_graph = [None] * batch_size
            for b, game in enumerate(infos["game"]):
                max_scores.append(game.max_score)
                if "uuid" in game.metadata:
                    game_id = game.metadata["uuid"].split("-")[-1]
                    # if game_id == '9WZ0sMB7s8x9CG50':
                    #     print(game_id)
                    game_ids.append(game_id)
                    game_names.append(game_id)
                    game_max_scores.append(game.max_score)
                    # if len(goal_graphs): #<<<<< uncomment
                    #     game_goal_graphs[b] = goal_graphs[game_id]
                    # if len(manual_world_graphs):
                    #     game_manual_world_graph[b] = manual_world_graphs[game_id]
                        # game_manual_world_graph[b]['graph'] = goal_graphs[game_id]

            if not game_ids:
                game_ids = range(num_games,num_games+batch_size)
                game_names.extend(game_ids)

            commands = ["restart"]*len(obs)
            scored_commands = [[] for b in range(batch_size)]
            last_scores = [0.0]*len(obs)
            scores = [0.0]*len(obs)
            dones = [False]*len(obs)
            nb_moves = [0]*len(obs)
            infos["goal_graph"] = game_goal_graphs
            infos["manual_world_graph"] = game_manual_world_graph
            agent.reset_parameters(opt.batch_size)
            # action_score_log = []
            for step_no in range(opt.max_step_per_episode):
                # filter look and examine actions
                if filter_examine_cmd and np.random.rand()<0.8:
                    for commands_ in infos["admissible_commands"]:  # [open refri, take apple from refrigeration]
                        for cmd_ in [cmd for cmd in commands_ if cmd.split()[0] in ["examine", "look", "inventory","go"]]:
                            commands_.remove(cmd_)

                # print(str(no_episode)+'-'+str(total_games_count-num_games)+'-'+str(step_no) + ': ')
                nb_moves = [step + int(not done) for step, done in zip(nb_moves, dones)]

                if agent.graph_emb_type and ('local' in agent.graph_type or 'world' in agent.graph_type):
                    # prune_nodes = opt.prune_nodes if no_episode >= opt.prune_episode and no_episode % 25 ==0 and step_no % 10 == 0 else False
                    prune_nodes = opt.prune_nodes
                    agent.update_current_graph(obs, commands, scored_commands, infos, opt.graph_mode, prune_nodes)

                commands = agent.act(obs, scores, dones, infos, scored_commands, action_type)
                obs, scores, dones, infos = env.step(commands)

                infos["goal_graph"] = game_goal_graphs
                infos["manual_world_graph"] = game_manual_world_graph

                for b in range(batch_size):
                    # action_score_log.append([game_ids[b], commands[b], scores[b]])
                    # print([game_ids[b], commands[b], scores[b]])
                    if scores[b] - last_scores[b] > 0:
                        last_scores[b] = scores[b]
                        scored_commands[b].append(commands[b])

                if all(dones):
                    break
                if step_no == opt.max_step_per_episode - 1:
                    dones = [True for _ in dones]

                # cmd_log_str = str(opt.run_no) + ',' + str(no_episode) + ',' + command + ',' + '|'.join(
                #     scored_commands[-3:]) + ',' + str(score)
                # cmd_log.append(cmd_log_str)
            agent.act(obs, scores, dones, infos, scored_commands, action_type)  # Let the agent know the game is done.
            # with open('sample_gpt2_hard_action_score_texts.txt', 'a', newline="") as fout:
            #     csv_writer = csv.writer(fout)
            #     csv_writer.writerows(action_score_log)

            if opt.verbose:
                print(".", end="")
            avg_eps_moves.extend(nb_moves)
            avg_eps_scores.extend(scores)
            avg_eps_norm_scores.extend([score/max_score for score, max_score in zip(scores, max_scores)])
        if opt.verbose:
            print("*", end="")
        agent.end_episode()
        game_identifiers.append(game_names)
        avg_moves.append(avg_eps_moves) # episode x # games
        avg_scores.append(avg_eps_scores)
        avg_norm_scores.append(avg_eps_norm_scores)
        max_poss_scores.append(game_max_scores)
        if (no_episode + 1) % 50 == 0:
            dump(avg_moves, avg_norm_scores, avg_scores, game_identifiers, max_poss_scores, no_episode + 1, opt)
        # if (no_episode + 1) % 1 == 0:
        #     torch.save(agent.model.state_dict(), getUniqueFileHandler(opt.results_filename, ext='.pt'))
    env.close()
    game_identifiers = np.array(game_identifiers)
    avg_moves = np.array(avg_moves)
    avg_scores = np.array(avg_scores)
    avg_norm_scores = np.array(avg_norm_scores)
    max_poss_scores = np.array(max_poss_scores)
    if opt.verbose:
        # game_avg_moves = np.mean(avg_moves,axis=0)
        # game_norm_scores = np.mean(avg_norm_scores, axis=0)
        # game_avg_scores = np.mean(avg_scores,axis=0)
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
        # if log_file_loc is not None and opt.run_no < 25 or opt.run_no > 174:
        #     with open(log_file_loc + '_run' + str(opt.run_no) + '.log', 'w') as log_file_handler:
        #         log_file_handler.writelines("%s\n" % cmd_log_str for cmd_log_str in cmd_log)

        ## Dump log files .....
        dump(avg_moves, avg_norm_scores, avg_scores, game_identifiers, max_poss_scores, -1, opt)
    return avg_scores, avg_norm_scores, avg_moves


def dump(avg_moves, avg_norm_scores, avg_scores, game_identifiers, max_poss_scores, episodes, opt):
    str_result = {opt.mode + 'game_ids': game_identifiers, opt.mode + 'max_scores': max_poss_scores,
                  opt.mode + 'scores_runs': avg_scores, opt.mode + 'norm_score_runs': avg_norm_scores,
                  opt.mode + 'moves_runs': avg_moves}
    res_file_name = opt.results_filename
    if episodes != -1:
        max_eps = str(opt.no_train_episodes) + "episodes"
        res_file_name = opt.results_filename.replace(max_eps, f"{episodes}episodes")
    results_ofile = getUniqueFileHandler(res_file_name + '_' + opt.mode + '_results')
    pickle.dump(str_result, results_ofile)
    results_ofile.close()


if __name__ == '__main__':
    random.seed(42)

    # --game_dir ./games/example_games --difficulty_level medium --game_name *.ulx --nruns 1 --no_train_episodes 10
    # --batch_size 1 --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0
    # --agent_type knowledgeaware --graph_type local+world --graph_mode full --graph_emb_type numberbatch
    # --kg_loc kg/conceptnet/kg.txt

    parser = argparse.ArgumentParser(add_help=False)

    # game files and other directories
    parser.add_argument('--agent_type', default='knowledgeaware', choices=['random', 'gpt2-lm','bert-lm','simple', 'oracle','knowledgeaware'],
                        help='Agent type for the text world: (random, simple, knowledgeable)')
    parser.add_argument('--game_dir', default='./games/testbed', help='Location of the game e.g ./games/testbed')
    parser.add_argument('--game_name', help='Name of the game file e.g., kitchen_cleanup_10quest_1.ulx, *.ulx, *.z8')
    parser.add_argument('--results_dir', default='./results', help='Path to the results files')
    parser.add_argument('--logs_dir', default='./logs', help='Path to the logs files')

    # optional arguments (if game_name is given) for game files
    parser.add_argument('--training_size', type=int, choices=[0, 1, 10, 20, 100], default=0,
                        help='Number of available games. Use 0 for all the games in the folder.')
    parser.add_argument('--batch_size', type=int, default='1', help='Number of the games per batch')
    parser.add_argument('--difficulty_level', default='easy',
                        help='difficulty level of the games')

    # Experiments
    parser.add_argument('--initial_seed', type=int, default=42)
    parser.add_argument('--nruns', type=int, default=1)
    parser.add_argument('--runid', type=int, default=0)
    parser.add_argument('--no_train_episodes', type=int, default=100)
    parser.add_argument('--no_eval_episodes', type=int, default=5)
    parser.add_argument('--train_max_step_per_episode', type=int, default=50)
    parser.add_argument('--eval_max_step_per_episode', type=int, default=50)
    parser.add_argument('--verbose', action='store_true', default=True)

    parser.add_argument('--hidden_size', type=int, default=64, help='num of hidden units for embeddings')
    parser.add_argument('--hist_scmds_size', type=int, default=3, help='Number of recent scored command history to use')
    parser.add_argument('--ngram', type=int, default=3)
    parser.add_argument('--token_extractor', default='max', help='token extractor: (any or max)')
    parser.add_argument('--corenlp_url', default='http://localhost:9000/',
                        help='URL for Stanford CoreNLP OpenIE Server for the relation extraction for the local graph')
    parser.add_argument('--dropout_ratio', type=float, default=0.0, help='Dropout ratio')

    parser.add_argument('--noun_only_tokens', action='store_true', default=False,
                        help=' Allow only noun for the token extractor')
    parser.add_argument('--use_stopword', action='store_true', default=False,
                        help=' Use stopwords for the token extractor')
    parser.add_argument('--graph_type', default='', choices=['', 'local','world','local+world'],
                        help='What type of graphs to be generated')
    parser.add_argument('--graph_only', action='store_true', default=False,
                        help=' Use graph only information to select the command')
    parser.add_argument('--graph_mode', default='evolve', choices=['full', 'evolve'],
                        help='Give Full ground truth graph or evolving knowledge graph: (full, evolve)')
    parser.add_argument('--local_evolve_type', default='self', choices=['self', 'ground'],
                        help='Type of the generated/evolving strategy for local graph')
    parser.add_argument('--world_evolve_type', default='self_plus', choices=['self','self_plus', 'khop','khop+prune','manual'],
                        help='Type of the generated/evolving strategy for world graph')
    parser.add_argument('--prune_nodes', action='store_true', default=False,
                        help=' Allow pruning of low-probability nodes in the world-graph')
    parser.add_argument('--prune_start_episode', type=int, default=1, help='Starting the pruning from this episode')

    # Embeddings
    parser.add_argument('--emb_loc', default='embeddings/', help='Path to the embedding location')
    parser.add_argument('--kg_loc', default='../knowledge_graph/kg.txt', help='Path to the knowledge graph location')

    parser.add_argument('--word_emb_type', default='glove',
                        help='Embedding type for the observation and the actions: ...'
                             '(random, glove, numberbatch, fasttext). Use utils.generic.load_embedings ...'
                             ' to take car of the custom embedding locations')
    parser.add_argument('--graph_emb_type', help='Knowledge Graph Embedding type for actions: (numberbatch, complex)')
    parser.add_argument('--action_score_type', default='linear', choices=['linear','relevance'],
                                                    help='Scoring type for selecting the final commands for each game')
    parser.add_argument('--egreedy_epsilon', type=float, default=0.0, help="Epsilon for the e-greedy exploration")

    parser.add_argument('--comb_type', default='coattn', choices=['','indep', 'merge', 'coattn'],
                        help='Methods to combine the graph types')
    parser.add_argument('--attention_type', default='simple', choices=['simple', 'sparse'],
                        help=' Use attention for GAT and graph co-attention. Default ')

    opt = parser.parse_args()
    print(opt)
    print('Pytorch is using '+str(device))
    print('Cuda Available: ' + str(torch.cuda.is_available()))

    random.seed(opt.initial_seed)
    np.random.seed(opt.initial_seed)
    torch.manual_seed(opt.initial_seed)  # For reproducibility
    if torch.cuda.is_available():
        torch.cuda.manual_seed(opt.initial_seed)
        torch.backends.cudnn.deterministic = True
    # yappi.start()

    scores_runs = []
    norm_score_runs = []
    moves_runs = []
    test_scores_runs = []
    test_norm_score_runs = []
    test_moves_runs = []

    random_action = False
    if opt.agent_type == 'random':
        random_action = True
        opt.graph_emb_type = None
    if opt.agent_type == 'oracle':
        opt.graph_type = 'world'
        opt.graph_mode = 'full'
        opt.world_evolve_type = 'manual'
    if 'lm' in opt.agent_type:
        opt.word_emb_type = None
    if opt.agent_type == 'simple' or 'lm' in opt.agent_type:
        opt.graph_type = ''
        opt.graph_emb_type = None
        opt.comb_type = ''

    if not opt.prune_nodes:
        opt.prune_start_episode = opt.no_train_episodes
    tk_extractor = extractor.get_extractor(opt.token_extractor)

    check_kg = (opt.agent_type == 'knowledgeaware')
    head_str = ''
    head_str += 'kg_'+opt.attention_type+opt.comb_type if check_kg else opt.agent_type
    if opt.action_score_type == 'relevance':
        head_str += '_drrn'
    if opt.graph_only:
        head_str += '_graphonly'
    results_filename = opt.results_dir + '/' + head_str + '_' + opt.game_dir.split('/')[-1] + '_' + (
        opt.graph_mode + '_' + opt.graph_type + '_' if opt.graph_type else '') + (
                           str(opt.word_emb_type) + '_' if opt.word_emb_type else '') + (
                           str(opt.graph_emb_type) + '_' if opt.graph_emb_type else '') + str(
        opt.nruns) + 'runs_' + str(opt.no_train_episodes) + 'episodes_' + str(opt.hist_scmds_size) + 'hsize_' + str(
        opt.egreedy_epsilon) + 'eps_' + opt.difficulty_level + '_' + opt.local_evolve_type + '_' + opt.world_evolve_type + '_' + str(
        opt.runid) + 'runId' + '_'+ str(opt.train_max_step_per_episode)+'steps'
    opt.results_filename = results_filename
    graph = None
    # if opt.graph_emb_type and 'world' in opt.graph_type:
    #     graph, _, _ = construct_kg(opt.kg_loc)

    seeds = [random.randint(1, 100) for _ in range(opt.nruns)]

    # emb_types = [opt.word_emb_type, opt.graph_emb_type]
    # emb_dict = utils.load_multiple_embeddings(opt.emb_loc, emb_types)  # dict of emb_type:embeddings
    # # emb_models = [emb_dict[emb_type] if emb_type in emb_dict else None for emb_type in emb_types]

    for n in range(0, opt.nruns):
        opt.run_no = n
        opt.seed = seeds[n]
        random.seed(opt.seed)
        np.random.seed(opt.seed)
        torch.manual_seed(opt.seed)  # For reproducibility
        if torch.cuda.is_available():
            torch.cuda.manual_seed(opt.seed)

        tokenizer = Tokenizer(noun_only_tokens=opt.noun_only_tokens, use_stopword=opt.use_stopword, ngram=opt.ngram,
                              extractor=tk_extractor)
        rel_extractor = RelationExtractor(tokenizer, openie_url=opt.corenlp_url)
        myagent = agent.KnowledgeAwareAgent(graph, opt, tokenizer,rel_extractor, device)
        myagent.type = opt.agent_type
        # myagent.model.load_state_dict(torch.load('./results/emnlp/networkx/knowledgeaware_cleanup_evolve_local+world_glove_numberbatch-1runs_100episodes_3hsize_0.0eps_easy_ground_self_plus_1runId.pt'))

        print("Training ...")
        myagent.train(opt.batch_size)  # Tell the agent it should update its parameters.
        opt.mode = "train"
        opt.nepisodes = opt.no_train_episodes  # for training
        opt.max_step_per_episode=opt.train_max_step_per_episode
        print("\n RUN ", n, "\n")
        starttime = time()
        scores, norm_scores, moves = play(myagent, opt, random_action=random_action)
            # ,log_file_loc=results_filename)  # uncomment to get detailed log file
        print("Trained in {:.2f} secs".format(time() - starttime))

        # Save train model
        torch.save(myagent.model.state_dict(), getUniqueFileHandler(results_filename, ext='.pt'))

        # Uncomment to do testing along with training
        for split in ["test", "valid"]:
            print(f"Testing on {split} games...")
            myagent.test(opt.batch_size)
            opt.mode = split
            opt.nepisodes = opt.no_eval_episodes  # for testing
            opt.max_step_per_episode = opt.eval_max_step_per_episode
            print("\n RUN ", n, "\n")
            starttime = time()
            test_scores, test_norm_scores, test_moves = play(myagent, opt, random_action=random_action)
            print("Tested in {:.2f} secs".format(time() - starttime))

        # del myagent
        # if torch.cuda.is_available():
        #     torch.cuda.empty_cache()

    # yappi.get_func_stats().print_all()
