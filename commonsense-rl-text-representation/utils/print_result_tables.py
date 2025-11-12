import pickle
import pandas as pd
import numpy as np
from scipy import stats
import os


if __name__ == "__main__":
    experiments = {
        "Easy": {
            "files": [os.path.join("results/final/twc-easy", f) for f in sorted(os.listdir("results/final/twc-easy/"))]
        },
        "Medium": {
            "files": [os.path.join("results/final/twc-medium", f) for f in sorted(os.listdir("results/final/twc-medium/"))]
        },
        "Hard": {
            "files": [os.path.join("results/final/twc-hard", f) for f in sorted(os.listdir("results/final/twc-hard/"))]
        }
    }
    

    data_dict = {}
    data_table = {"valid": list(), "test": list()}
    for exp_diff in experiments:
        if not exp_diff in data_dict:
            data_dict[exp_diff] = dict()
            
        dfs = [pd.read_pickle(f) for f in experiments[exp_diff]['files']]
        model_names = [os.path.basename(f).split("+")[0] for f in experiments[exp_diff]['files']]
        for i, df in enumerate(dfs):
            df['model'] = pd.Series([model_names[i]] * len(df))
        
        df = pd.concat(dfs)
        for m in df['model'].unique():
            d1 = df[df['model'] == m]
            data_dict[exp_diff][m] = dict()
            for split in d1['modes'].unique():
                data_dict[exp_diff][m][split] = dict()
                d2 = d1[d1['modes']==split]
                d2 = d2[d2['no_episodes'] == d2['no_episodes'].max()]
                score_mean, score_std = d2['norm_scores'].mean(), stats.sem(d2['norm_scores'])  # d2['norm_scores'].std(ddof=0)
                moves_mean, moves_std = d2['moves'].mean(), stats.sem(d2['moves'])  # d2['moves'].std(ddof=0)
                data_dict[exp_diff][m][split]['norm_scores'] = (score_mean, score_std)
                data_dict[exp_diff][m][split]['moves'] = (moves_mean, moves_std)


        # print(data_dict)

    for split in ['valid', 'test']:
        print("\n---", split)
        for model in sorted(data_dict['Easy']):
            data_row = (model.capitalize(), *data_dict['Easy'][model][split]['norm_scores'], *data_dict['Easy'][model][split]['moves'], \
                        *data_dict['Medium'][model][split]['norm_scores'], *data_dict['Medium'][model][split]['moves'], \
                        *data_dict['Hard'][model][split]['norm_scores'], *data_dict['Hard'][model][split]['moves']    )
            print("%s & $%.2f \pm %.2f$ & $%d \pm %d$ & $%.2f \pm %.2f$ & $%d \pm %d$ & $%.2f \pm %.2f$ & $%d \pm %d$ \\\\" \
                    % data_row)
            data_table[split].append(data_row)

    # for split in ['valid', 'test']:
    #     print("\n---", split)

    #     data = np.array(data_table[split])

    #     score_indices = [1, 5, 9]
    #     move_indices = [3, 7, 11]

        
        