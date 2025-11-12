import pandas as pd
import pickle
import re
import os


def read_pickle(file):
    with open(file, 'rb') as fin:
        data = pickle.load(fin)
    
    return data

def get_run_number(file):
    s = re.search("\((?P<run_no>\d+)\)(?=.pkl)", file)
    if s:
        return int(s.group('run_no'))
    else:
        return 0

def get_dataframe(file):
    """
    Reads a pickle result file and converts it to a pandas DataFrame.

    Args:
        file(str) : Path to input results file.

    Returns:
        df(pd.DataFrame) : The converted pandas DataFrame.
    """
    data = read_pickle(file)
    mode = re.search(r'(train|valid|test)', file).group(0)
    run_no = get_run_number(file)

    game_ids = list()
    for l in data['%sgame_ids' % mode]:
        game_ids.extend(l)

    max_scores = list()
    for l in data['%smax_scores' % mode]:
        max_scores.extend(l)

    scores = list()
    for l in data['%sscores_runs' % mode]:
        scores.extend(l)

    norm_scores = list()
    for l in data['%snorm_score_runs' % mode]:
        norm_scores.extend(l)

    moves = list()
    for l in data['%smoves_runs' % mode]:
        moves.extend(l)

    no_episodes = list()
    for i in range(len(data['%sgame_ids' % mode])):
        no_episodes.extend([i] * len(data['%sgame_ids' % mode][i]))

    modes = [mode] * len(moves)
    run_nums = [run_no] * len(moves)

    # print(len(no_episodes))
    # print(len(scores))
    # print(len(moves))
    # print(len(max_scores))
    # print(len(norm_scores))
    # print(len(game_ids))
    # print(len(modes))
    # print(len(run_nums))

    d = {
        'no_episodes': no_episodes,
        'scores': scores,
        'moves': moves,
        'max_scores': max_scores,
        'norm_scores': norm_scores,
        'game_identifiers': game_ids,
        'modes': modes,
        'run_nums': run_nums
    }

    df = pd.DataFrame(d)

    return df

base_path = "../pkl/"
episodes=100
exp_name='simple_iqa_glove'
runId = 1
difficulty = 'easy'

files = os.listdir(base_path)

df = None
fname = ''
for file in files:
    if re.search(exp_name, file) and re.search("%depisodes" % episodes, file) and re.search("%drunId" % runId, file) and re.search(difficulty, file):
        fname = file
        # Name matches all requirements
        dd = get_dataframe(os.path.join(base_path, file))
        if df is None:
            df = dd
        else:
            df = pd.concat((df, dd))

print(df)

output_file = re.search(".+steps", fname).group(0)+'.pkl'
output_file = output_file.replace('simple_', 'simple+')
df.to_pickle(os.path.join(base_path, output_file))