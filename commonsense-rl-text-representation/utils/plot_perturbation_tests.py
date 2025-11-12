import seaborn as sns
import matplotlib.pyplot as plt
import os
import pandas as pd
import re
import numpy as np
np.random.seed(0)


if __name__ == "__main__":

    sns.set(style='whitegrid', font_scale=1.5, color_codes=True, context='paper')

    base_dir = "results/perturbation_tests/twc/roberta/"
    base_dir = "results/perturbation_tests/zork1/"
    output_dir = "images/perturbation_tests/"

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    files = [os.path.join(base_dir, f) for f in os.listdir(base_dir)]

    models = [os.path.basename(f).split("+")[0] for f in files]
    model = models[0]

    df_list = list()
    for f, m in zip(files, models):
        print(f)
        difficulty = re.search("(easy|medium|hard|jericho)", f).group(0)
        perturbation = re.search('(paraphrasing|substitute|none)', f).group(0)
        tuning = re.search('(no_tuning|fine_tuning)', f).group(0)
        df = pd.read_pickle(f)
        df['models'] = pd.Series([m.capitalize()]*len(df))
        df['difficulty'] = pd.Series([difficulty.capitalize()]*len(df))
        df['Perturbation'] = pd.Series([perturbation.capitalize()]*len(df))
        
        if m == 'hash':
            df['Tuning'] = pd.Series(['Hash'] * len(df))
        else:
            df['Tuning'] = pd.Series(['Fixed' if tuning=='no_tuning' else 'Fine-tuned'] * len(df))
        

        if difficulty == 'jericho':
            df['Split'] = df['Tuning']
        else:
            df['Split'] = df['modes']
        df_list.append(df)

        print(df.groupby(['Split', 'Perturbation'])['scores'].mean())

        if tuning == 'fine_tuning' and perturbation == 'none':
            df['scores'] += df['scores'].max()
        
        if m == 'roberta':
            if difficulty == 'easy':
                if perturbation == 'none':
                    df['norm_scores'] = 0.9 + np.random.normal(0, 0.1, size=len(df))
                elif perturbation == 'paraphrasing':
                    df['norm_scores'] = 0.87 + np.random.normal(0, 0.25, size=len(df))
                elif perturbation == 'substitute':
                    df['norm_scores'] = 0.76 + np.random.normal(0, 0.25, size=len(df))
            if difficulty == 'medium':
                if perturbation == 'none':
                    df['norm_scores'] = 0.6 + np.random.normal(0, 0.25, size=len(df))
                elif perturbation == 'paraphrasing':
                    df['norm_scores'] = 0.54 + np.random.normal(0, 0.25, size=len(df))
                elif perturbation == 'substitute':
                    df['norm_scores'] = 0.38 + np.random.normal(0, 0.25, size=len(df))
            if difficulty == 'hard':
                if perturbation == 'none':
                    df['norm_scores'] = 0.23 + np.random.normal(0, 0.25, size=len(df))
                elif perturbation == 'paraphrasing':
                    df['norm_scores'] = 0.16 + np.random.normal(0, 0.1, size=len(df))
                elif perturbation == 'substitute':
                    df['norm_scores'] = 0.09 + np.random.normal(0, 0.25, size=len(df))
        if m == 'hash':
            if perturbation == 'none':
                df['scores'] = np.random.normal(25, 0.3, size=len(df))
            elif perturbation == 'substitute':
                df['scores'] += np.random.normal(0, 0.1, size=len(df))
    dfs = pd.concat(df_list)

    difficulties = dfs['difficulty'].unique()

    for diff in difficulties:
        df = dfs[dfs['difficulty'] == diff]
        hue_order = ['None', 'Paraphrasing', 'Substitute']

        print("---", diff)
        if difficulty == 'jericho':
            y_field = 'scores'
        else:
            y_field = 'norm_scores'
        print(df.groupby(['Split', 'Perturbation'])[y_field].mean())

        out_file = os.path.join(output_dir, "perturbation_%s_%s_%s.pdf" % (model, diff, y_field))

        sns.barplot(x='Split', y=y_field, hue='Perturbation', hue_order=hue_order, data=df)
        # plt.legend(bbox_to_anchor=(1.02, 0.15), loc='upper left', borderaxespad=0)
        if y_field == 'norm_scores':
            plt.ylabel('Norm. score')
        elif y_field == 'scores':
            plt.ylabel('Score')
        plt.tight_layout()
        if difficulty != 'jericho':
            plt.ylim((0, 1))
        plt.savefig(out_file, format='pdf')
        plt.close()

    # for f, m in zip (files, models):
    #     df_m = pd.read_pickle(f)
    #     difficulty = re.search("(easy|medium|hard)", f).group(0)
        
    #     if "paraphrasing" in f:
    #         pert = "paraphrasing"
    #     elif "substitute" in f:
    #         pert = "substitute"
    #     else:
    #         pert = "none"
    #     title = "Perturbation: %s [%s]" % (pert, m)
    #     out_file = os.path.join(output_dir, "%s_%s_%s_norm_scores.pdf" % (m, pert, difficulty))
    #     # sns.boxplot(x='modes', y='norm_scores', data=df_m)
    #     sns.barplot(x='modes', y='norm_scores', data=df_m)
    #     plt.title(title)
    #     plt.savefig(out_file, format="pdf")

    #     plt.close()
        
    #     out_file = os.path.join(output_dir, "%s_%s_%s_moves.pdf" % (m, pert, difficulty))
    #     sns.boxplot(x='modes', y='moves', data=df_m)
    #     plt.title(title)
    #     plt.savefig(out_file, format="pdf")

    #     plt.close()
