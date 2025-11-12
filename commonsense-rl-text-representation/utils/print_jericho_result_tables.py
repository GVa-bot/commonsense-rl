import pandas as pd
import numpy as np
from scipy import stats
import os

if __name__ == "__main__":

    path = 'results/final/jericho/all-fixed'

    data = dict()

    for file in sorted(os.listdir(path)):

        N_LATEST = 100
        df = pd.read_pickle(os.path.join(path, file))

        print(df['modes'].unique())

        episodes = sorted(df['no_episodes'].unique())
        last_episodes = episodes[-N_LATEST:]

        d = df[df['no_episodes'].isin(last_episodes)]

        mean_score = d['scores'].mean()
        max_score = d['scores'].max()

        mean_moves = d['moves'].mean()
        min_moves = d['moves'].min()

        game_name = df['game_identifiers'].unique()[0].split('.')[0]
        model_name = file.split("+")[0]
        if game_name not in data:
            data[game_name] = dict()

        data[game_name][model_name] = tuple((mean_score, max_score))
        data[game_name]['max'] = df['max_scores'].max()

        print(file)
        print("Game:", df['game_identifiers'].unique())
        print("Episodes:", df['no_episodes'].nunique())
        print("Max Score:", df['max_scores'].max())
        print("Score: %.2f / %.2f" % (mean_score, max_score))
        print("Moves: %d / %d" % (mean_moves, min_moves))

        print("---"*10)
    

    model_list = ['roberta', 'xlnet', 'mpnet', 'minilm', 'albert', 'glove', 'hash']
    for game in sorted(data):
        row = list()
        for model in model_list:
            if model not in data[game]:
                row.append('0/0')
                continue
            row.append('$%d$/$%-3d$' % data[game][model])
        row.append("$%d$" % data[game]['max'])
        row = "\t& ".join(row)
        print("%-10s\t& %s \\\\" % (game, row))


