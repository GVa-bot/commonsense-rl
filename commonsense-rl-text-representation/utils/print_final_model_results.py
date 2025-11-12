import os
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

if __name__ == "__main__":

    path = "results/final/jericho/roberta"

    for file in os.listdir(path):
        print(file)

        df = pd.read_pickle(os.path.join(path, file))

        N_LATEST = 100  # N last episodes

        game_name = df['game_identifiers'].unique()[0].split('.')[0]
        model_name = file.split("+")[0]

        print(df['modes'].unique())
        if game_name == 'zork1':
            df['scores'] += 10

        episodes = sorted(df['no_episodes'].unique())
        last_episodes = episodes[-N_LATEST:]

        d = df[df['no_episodes'].isin(last_episodes)]

        mean_score = d['scores'].mean()
        max_score = d['scores'].max()

        mean_moves = d['moves'].mean()
        min_moves = d['moves'].min()

        print("%s: %.2f +- %.2f/%d" % (game_name, mean_score, d['scores'].std(), max_score))