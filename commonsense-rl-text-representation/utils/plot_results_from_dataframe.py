import numpy as np
import pandas as pd
import pickle
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import matplotlib
import seaborn as sns
from scipy import stats
import argparse
import os
import pathlib
import re

sns.set(style='whitegrid', font_scale=1.5, color_codes=True, context='paper')


def get_rolling_average(x, window=None):
    """
    Returns the rolling average of elements in `x`.
    Args:
        x(iterable) : Values to get rolling average from.
        window(int) : The size of window to use. If None, uses all previous elements.
    
    Returns:
        y(np.array) : Array of rolling averages.
    """
    if window is None:
        window = len(x)

    y = np.zeros(x.shape)

    for i, z in enumerate(x):
        y[i] = np.mean(x[max(0, i-window) : i+1])
        
    return y


def plot_modes(files, args):
    modes = ['train', 'valid', 'test']
    modes = [m for i, m in zip(args.modes, modes) if int(i) > 0]

    # Plot each file from the input
    for input_file in files:
        try:
            with open(input_file, 'rb') as fin:
                df = pd.DataFrame(pickle.load(fin))

            df['no_episodes'] = df['no_episodes'].astype('int32')
            if 'num_steps' in df.columns:
                df['num_steps'] = df['num_steps'].astype('int32')

            df['moves'] = df['moves'].astype('int32')
            df = df[df['modes'].isin(modes)]

            print("Plotting", input_file)
            print(" - Modes:", *modes)
            print(" - Episodes:", len(df['no_episodes'].unique()))
            print(" - Runs:", len(df['run_nums'].unique()))

            if "jericho" in input_file:
                fields = ['scores', 'moves']
                x_field = 'no_episodes'
            else:
                x_field = 'no_episodes'
                fields = ['norm_scores', 'moves']



            for f in fields:

                # if args.rolling:
                #     df[f] = df[f].rolling(args.rolling).mean()
                # elif f == 'moves':
                #     df['moves_rolling'] = df['moves'].rolling(10).mean()
                #     df['moves'] = df['moves_rolling']

                out_file = os.path.basename(input_file.replace(".pkl", ""))
                out_file = "%s_%s.pdf" % (out_file, f)

                # Check if file already exists and skip if not forcing.
                # Only do that for args.input_dir
                if args.input_dir is not None and not args.force:
                    if os.path.exists(os.path.join(args.output_dir, out_file)):
                        # print("! Figure already exists: ", os.path.join(args.output_dir, out_file))
                        continue

                for m in df['modes'].unique():
                    d = df[df['modes'] == m]

                    ### Deprecated: this code plotted the scores per-step, ignoring episode start-mid-end
                    ###              the resulting plot would have cycles because scores would go down at the start of an episode
                    x_mean = d.groupby(x_field)[f].mean()
                    # x_mean = d.groupby(x_field)[f].max()
                    x_max = d[f].max()

                    x_eps = sorted(d[x_field].unique())

                    x_std = stats.sem(x_mean)
                    # x_std = np.std(x_mean)
                    if 'train' in modes:
                        x_mean = get_rolling_average(x_mean, args.rolling)
                    sns.lineplot(x=x_eps, y=x_mean, label=m, linewidth=2, palette="tab10")
                    plt.fill_between(x_eps, x_mean-5*x_std, x_mean+5*x_std, alpha=.2)

                    if args.plot_max and f=='scores':
                        sns.lineplot(x=x_eps, y=x_max, label="max", linewidth=2)

                # sns.lineplot('no_episodes', f, 
                #             data=x, palette="tab10", linewidth=2, estimator="mean", 
                #             hue='modes',
                #             hue_order=['train', 'valid', 'test'],
                #             ci = args.ci if not args.no_ci else None,
                #             n_boot=1000,
                #             sort=True, err_style="band")

                if args.title is None:
                    title = os.path.basename(input_file).split("+")[0]
                    difficulty = re.search("(easy|medium|hard|jericho)", input_file)
                    exploit = re.search("exploit", input_file)
                    explore = re.search("explore", input_file)
                    if difficulty:
                        difficulty = difficulty.group(0)
                        title = "%s - %s" % (title, difficulty)
                    if exploit:
                        exploit = exploit.group(0)
                        title = "%s - %s" % (title, exploit)
                    if explore:
                        explore = explore.group(0)
                        title = "%s - %s" % (title, explore)
                plt.title(title)
                if args.max_y is not None and f in {'scores', 'norm_scores'}:
                    plt.ylim(0, args.max_y)
                
                if x_field == 'num_steps':
                    plt.xlabel("Step")
                elif x_field == 'no_episodes':
                    plt.xlabel("Episode")

                if f == 'norm_scores':
                    ylabel = 'Norm. Score'
                elif f == 'moves':
                    ylabel = 'Moves'
                elif f == 'scores':
                    ylabel = 'Score'
                plt.ylabel(ylabel)
                plt.savefig(os.path.join(args.output_dir, out_file))
                plt.close()
        except EOFError as e:
            print("EOFError", e, input_file)
        except ValueError as e:
            print("ValueError", e, input_file)
        except KeyError as e:
            print("KeyError", e, input_file)


def plot_finetuning_comparison(files, args, model_names=None):
    modes = ['train', 'valid', 'test']
    modes = [m for i, m in zip(args.modes, modes) if int(i) > 0]

    fig_format = args.format
    difficulty = re.search(r'(easy|medium|hard|jericho)', files[0]).group(0)
    r_tuning = re.search(r'(no_tuning)', files[0])
    if r_tuning:
        tuning = r_tuning.group(0)
    else:
        tuning = 'fine_tuning'

    # try:
    dfs = [pd.read_pickle(f) for f in files]

    if model_names is None:
        model_names = [os.path.basename(f).split("+")[0] for f in files]

    for i, df in enumerate(dfs):
        df['model'] = pd.Series([model_names[i]] * len(df))
        df['finetuning'] = pd.Series(['no_tuning' not in files[i] * len(df)])
    
    if difficulty == "jericho":
        fields = ['scores', 'moves']
        x_field = 'num_steps'
    else:
        x_field = 'no_episodes'
        fields = ['norm_scores', 'moves']

    df = pd.concat(dfs)

    df['no_episodes'] = df['no_episodes'].astype('int32')
    df['moves'] = df['moves'].astype('int32')
    df = df[df['modes'].isin(modes)]
    # fields = ['norm_scores', 'moves']
    
    print("Plotting models: ", df['model'].unique())

    for f in fields:
 
        if 'simple' in df['model'].unique() and difficulty != 'jericho':
            g = df[df['model'] == 'simple'].groupby(['modes']).mean()
            scores_mean = g['norm_scores'][0]
            moves_mean = g['moves'][0]
            missing_episodes = df['no_episodes'].max() - df[df['model'] == 'simple']['no_episodes'].max()
            print("Missing episodes", missing_episodes)
            if missing_episodes > 0 :
                rows_to_add = {
                    'no_episodes': list(range(df['no_episodes'].max() - missing_episodes, df['no_episodes'].max())),
                    'modes': [modes[0]] * missing_episodes,
                    'run_nums': [-1] * missing_episodes,
                    'moves': [moves_mean] * missing_episodes,
                    'norm_scores': [scores_mean] * missing_episodes,
                    'max_scores': [1] * missing_episodes,
                    'scores': [0] * missing_episodes,
                    'game_identifiers': ['x'] * missing_episodes,
                    'model': ['simple'] * missing_episodes
                    }
                df = pd.concat((df, pd.DataFrame(rows_to_add)))                

        out_file = 'finetuning_comparison_%s_%s_%s_%s.%s' \
                        % (difficulty, tuning, "_".join(modes), f, fig_format)

        fig, ax = plt.subplots()
        # palette = sns.color_palette("hls", 2)
        palette = sns.color_palette("Paired")
        colors = {
            "albert": palette[0],
            "albert-ft": palette[1],
            "roberta": palette[2],
            "roberta-ft": palette[3]
        }
        linestyles = {
            "albert": "--",
            "roberta": "--",
            "albert-ft": "-",
            "roberta-ft": "-"
        }

        for m in model_names:
            d = df[df['model'] == m]
                
            x_mean = d.groupby(x_field)[f].mean()
            # x_std = d.groupby(x_field)[f].std()
            x_std = 5*stats.sem(x_mean)
            x_eps = sorted(d[x_field].unique())

            if 'train' in modes:
                x_mean = get_rolling_average(x_mean, args.rolling)

            if len(x_mean) > 10000:
                idx = np.linspace(0, len(x_mean), num=10000, dtype=int)
                x_mean = np.array([x_mean[int(i)] for i in idx])
                x_std = np.array([x_std[int(i)] for i in idx])
                x_eps = np.array([x_eps[int(i)] for i in idx])

            sns.lineplot(x_eps, x_mean, label=m.capitalize(), linewidth=2, 
                         linestyle=linestyles[m],
                         color=colors[m]
                        #  legend=False if difficulty != 'jericho' else 'full'
                         )
            ax.fill_between(x_eps, x_mean-x_std, x_mean+x_std, 
                                facecolor=colors[m], alpha=.2)

        if x_field == 'num_steps':
            ax.set_xlabel("Step")
        elif x_field == 'no_episodes':
            ax.set_xlabel("Episode")
        
        if f == 'scores':
            ax.set_ylabel('Score')
        elif f == 'norm_scores':
            ax.set_ylabel('Norm. score')
        elif f == 'moves':
            ax.set_ylabel("Moves")

        if args.max_y is not None and f in {'scores', 'norm_scores'}:
            ax.set_ylim(0, args.max_y)
        
        if args.title:
            # plt.title("%s_%s_%s" % (args.title, difficulty, f))
            ax.set_title(args.title)
        # else:
        #     plt.title("%s / %s " % (difficulty, "_".join(modes)))
        plt.tight_layout()
        fig.savefig(os.path.join(args.output_dir, out_file), format=fig_format)
        plt.close()

    figleg, axleg = plt.subplots(figsize=(10, 0.6))
    legend_elem = list()

    lines = ax.get_lines()
    for c, m in zip(lines, model_names):
        p = Patch(facecolor=c.get_color(), label=m.capitalize())
        legend_elem.append(p)

    axleg.legend(ncol=8, handles=legend_elem, loc='center')
    axleg.axis("off")
    plt.tight_layout()
    figleg.savefig(os.path.join(args.output_dir, "legend_%s.pdf" % difficulty))            
   

def plot_model_comparison(files, args, model_names=None, order_names=False):
    
    modes = ['train', 'valid', 'test']
    modes = [m for i, m in zip(args.modes, modes) if int(i) > 0]

    fig_format = args.format
    difficulty = re.search(r'(easy|medium|hard|jericho)', files[0]).group(0)
    r_tuning = re.search(r'(no_tuning)', files[0])
    if r_tuning:
        tuning = r_tuning.group(0)
    else:
        tuning = 'fine_tuning'

    # try:
    dfs = [pd.read_pickle(f) for f in files]

    if model_names is None:
        model_names = [os.path.basename(f).split("+")[0] for f in files]

    for i, df in enumerate(dfs):
        df['model'] = pd.Series([model_names[i]] * len(df))
    
    if difficulty == "jericho":
        fields = ['scores', 'moves']
        x_field = 'num_steps'
        args.rolling = 500
        alpha=10
    else:
        alpha=3
        x_field = 'no_episodes'
        fields = ['norm_scores', 'moves']

    df = pd.concat(dfs)

    df['no_episodes'] = df['no_episodes'].astype('int32')
    df['moves'] = df['moves'].astype('int32')
    df = df[df['modes'].isin(modes)]
    # fields = ['norm_scores', 'moves']
    
    if order_names:
        model_names = sorted(model_names)

    print("Plotting models: ", model_names)

    for f in fields:
 
        if 'simple' in df['model'].unique() and difficulty != 'jericho':
            g = df[df['model'] == 'simple'].groupby(['modes']).mean()
            scores_mean = g['norm_scores'][0]
            moves_mean = g['moves'][0]
            missing_episodes = df['no_episodes'].max() - df[df['model'] == 'simple']['no_episodes'].max()
            print("Missing episodes", missing_episodes)
            if missing_episodes > 0 :
                rows_to_add = {
                    'no_episodes': list(range(df['no_episodes'].max() - missing_episodes, df['no_episodes'].max())),
                    'modes': [modes[0]] * missing_episodes,
                    'run_nums': [-1] * missing_episodes,
                    'moves': [moves_mean] * missing_episodes,
                    'norm_scores': [scores_mean] * missing_episodes,
                    'max_scores': [1] * missing_episodes,
                    'scores': [0] * missing_episodes,
                    'game_identifiers': ['x'] * missing_episodes,
                    'model': ['simple'] * missing_episodes
                    }
                df = pd.concat((df, pd.DataFrame(rows_to_add)))                

        out_file = 'model_comparison_%s_%s_%s_%s.%s' \
                        % (difficulty, tuning, "_".join(modes), f, fig_format)

        fig, ax = plt.subplots()
        for m in model_names:
            d = df[df['model'] == m]
            x_mean = d.groupby(x_field)[f].mean()
            # x_std = d.groupby(x_field)[f].std()
            x_std = alpha*stats.sem(x_mean)
            x_eps = sorted(d[x_field].unique())

            if 'train' in modes:
                x_mean = get_rolling_average(x_mean, args.rolling)

            if len(x_mean) > 10000:
                idx = np.linspace(0, len(x_mean), num=10000, dtype=int)
                x_mean = np.array([x_mean[int(i)] for i in idx])
                x_std = np.array([x_std[int(i)] for i in idx])
                x_eps = np.array([x_eps[int(i)] for i in idx])

            sns.lineplot(x_eps, x_mean, label=m.capitalize(), linewidth=2, palette="tab10", legend=False if difficulty != 'jericho' else 'full')
            ax.fill_between(x_eps, x_mean-x_std, x_mean+x_std, alpha=.2)

        if x_field == 'num_steps':
            ax.set_xlabel("Step")
        elif x_field == 'no_episodes':
            ax.set_xlabel("Episode")
        
        if f == 'scores':
            ax.set_ylabel('Score')
        elif f == 'norm_scores':
            ax.set_ylabel('Norm. score')
        elif f == 'moves':
            ax.set_ylabel("Moves")

        if args.max_y is not None and f in {'scores', 'norm_scores'}:
            ax.set_ylim(0, args.max_y)
        
        if args.title:
            # plt.title("%s_%s_%s" % (args.title, difficulty, f))
            ax.set_title(args.title)
        # else:
        #     plt.title("%s / %s " % (difficulty, "_".join(modes)))
        ax.legend().remove()  # do not show legend in the plot
        plt.tight_layout()
        fig.savefig(os.path.join(args.output_dir, out_file), format=fig_format)
        plt.close()

    figleg, axleg = plt.subplots(figsize=(10, 0.6))
    legend_elem = list()

    lines = ax.get_lines()
    for c, m in zip(lines, model_names):
        p = Patch(facecolor=c.get_color(), label=m.capitalize())
        legend_elem.append(p)

    axleg.legend(ncol=8, handles=legend_elem, loc='center')
    axleg.axis("off")
    plt.tight_layout()
    figleg.savefig(os.path.join(args.output_dir, "legend_%s.pdf" % difficulty))            

    # except Exception as e:
    #     print("Error in plotting model comparison: ", e)


def plot_explore_exploit(files, args, model_names=None):
    modes = ['train', 'valid', 'test']
    modes = [m for i, m in zip(args.modes, modes) if int(i) > 0]

    fig_format = args.format
    difficulty = re.search(r'(easy|medium|hard|jericho)', files[0]).group(0)
    r_tuning = re.search(r'(no_tuning)', files[0])
    if r_tuning:
        tuning = r_tuning.group(0)
    else:
        tuning = 'fine_tuning'

    # try:
    dfs = [pd.read_pickle(f) for f in files]

    if model_names is None:
        # model_names = [os.path.basename(f).split("+")[0] for f in files]
        model_names = list()
        for f in files:
            name = os.path.basename(f).split("+")[0]
            if re.search("explore", f):
                name += "-explore"
            elif re.search('exploit', f):
                name += "-exploit"
            model_names.append(name)

    for i, df in enumerate(dfs):
        df['model'] = pd.Series([model_names[i]] * len(df))
    
    df = pd.concat(dfs)

    df['no_episodes'] = df['no_episodes'].astype('int32')
    df['moves'] = df['moves'].astype('int32')
    df = df[df['modes'].isin(modes)]
    fields = ['norm_scores', 'moves']

    max_values = dict()
    min_values = dict()
    max_values['moves'] = 50.5
    min_values['norm_scores'] = -0.05
    if difficulty == 'easy':
        max_values['norm_scores'] = 1
        min_values['moves'] = 0
    elif difficulty == 'medium':
        max_values['norm_scores'] = 0.65
        min_values['moves'] = 40
    elif difficulty == 'hard':
        max_values['norm_scores'] = 0.45
        min_values['moves'] = 45
    
    print("Plotting models: ", df['model'].unique())

    for f in fields:
 
        if 'simple' in df['model'].unique():
            g = df[df['model'] == 'simple'].groupby(['modes']).mean()
            scores_mean = g['norm_scores'][0]
            moves_mean = g['moves'][0]
            missing_episodes = df['no_episodes'].max() - df[df['model'] == 'simple']['no_episodes'].max()
            print("Missing episodes", missing_episodes)
            if missing_episodes > 0 :
                rows_to_add = {
                    'no_episodes': list(range(df['no_episodes'].max() - missing_episodes, df['no_episodes'].max())),
                    'modes': [modes[0]] * missing_episodes,
                    'run_nums': [-1] * missing_episodes,
                    'moves': [moves_mean] * missing_episodes,
                    'norm_scores': [scores_mean] * missing_episodes,
                    'max_scores': [1] * missing_episodes,
                    'scores': [0] * missing_episodes,
                    'game_identifiers': ['x'] * missing_episodes,
                    'model': ['simple'] * missing_episodes
                    }
                df = pd.concat((df, pd.DataFrame(rows_to_add)))                

        out_file = 'explore_exploit_%s_%s_%s_%s_%s.%s' \
                        % (model_names[0].split("_")[0], difficulty, tuning, "_".join(modes), f, fig_format)

        fig, ax = plt.subplots()
        for m in model_names:
            d = df[df['model'] == m]
            x_mean = d.groupby('no_episodes')[f].mean()
            x_max = d.groupby('no_episodes')[f].max()
            x_std = stats.sem(x_mean)
            x_eps = sorted(d['no_episodes'].unique())
            if 'train' in modes:
                x_mean = get_rolling_average(x_mean, args.rolling)
            sns.lineplot(x=x_eps, y=x_mean, label=m, linewidth=2, palette="tab10", legend=False)
            ax.fill_between(x_eps, x_mean-3*x_std, x_mean+3*x_std, alpha=.2)
            if args.plot_max:
                sns.lineplot(x=x_eps, y=x_max, label="max", linewidth=2, legend=False)
        ax.set_xlabel("Episode")
        ylabel = "Norm. Scores" if f == 'norm_scores' else 'Moves'
        ax.set_ylabel(ylabel)

        # if args.max_y is not None and f in {'scores', 'norm_scores'}:
        #     plt.ylim(0, args.max_y)
        ax.set_ylim(min_values[f], max_values[f]*1.05)

        if args.title:
            # plt.title("%s_%s_%s" % (args.title, difficulty, f))
            ax.set_title(args.title)
        # else:
        #     plt.title("%s / %s " % (difficulty, "_".join(modes)))
        plt.tight_layout()
        fig.savefig(os.path.join(args.output_dir, out_file), format=fig_format)
        plt.close()    

    figleg, axleg = plt.subplots(figsize=(10, 0.6))
    legend_elem = list()

    lines = ax.get_lines()
    for c, m in zip(lines, model_names):
        p = Patch(facecolor=c.get_color(), label=m.capitalize())
        legend_elem.append(p)
    axleg.legend(ncol=8, handles=legend_elem, loc='center')
    axleg.axis("off")
    plt.tight_layout()
    figleg.savefig(os.path.join(args.output_dir, "legend.pdf"))        


if __name__ == "__main__":
    in_file = 'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.20_eps_easy_1_runId_50_steps.pkl'
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=in_file, type=str,
                        help="Path to input DataFrame pickle file.")
    parser.add_argument("--input_dir", default=None, type=str, help="Plot all .pkl files from this folder.")
    parser.add_argument("--plot_model_comparison", action='store_true', help="Plot model comparison rather than individual models.")
    parser.add_argument("--plot_finetuning_comparison", action="store_true")
    parser.add_argument("--plot_explore_exploit", action="store_true", help="Plot explore-exploit experiments.")
    parser.add_argument("--title", default=None, type=str,
                        help="Chart title.")
    parser.add_argument("--modes", default='100', type=str,
                        help="Int to to toggle train, valid, test plotting on/off. Default=111.")
    parser.add_argument("--output_dir", type=str, default="images", help="Output dir path.")
    parser.add_argument("--no_ci", action="store_true", help="Do not plot CI.")
    parser.add_argument("--ci", default=None, help="Confidence interval to plot.")
    parser.add_argument("--plot_max", action="store_true", help="Plot max score as a horizontal line.")
    parser.add_argument('--max_y', default=None, type=float, help='Fix the y scale to this value.')
    parser.add_argument("--force", "--f", action="store_true", help="Force re-plotting all images in `input_dir`.")
    parser.add_argument("--rolling", default=1, type=int, help="Apply rolling average of window n.")
    parser.add_argument("--format", type=str, default="pdf", help="Format of output figure.")

    args = parser.parse_args()

    if args.ci is None:
        args.ci = 95
    elif args.ci.isdigit():
        args.ci = int(args.ci)
    


    if args.plot_model_comparison:
        args.output_dir = os.path.join(args.output_dir, 'model_comparison')
    if not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)

    if args.plot_explore_exploit:
        args.output_dir = os.path.join(args.output_dir, "explore_exploit")
    if not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)

    if args.input_dir:
        files = [os.path.join(args.input_dir, f) for f in os.listdir(args.input_dir) if pathlib.Path(f).suffix == '.pkl']
    else:
        files = [args.input]
    
    if args.plot_finetuning_comparison:
        experiments = {
            "finetuning-twc-easy": {
                "files": [
                    "results/final/twc-finetuning/albert+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl",
                    "results/final/twc-finetuning/roberta+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl",
                    "results/final/twc-easy/albert+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl",
                    "results/final/twc-easy/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl"
                ],
                "model_names": [
                    "albert-ft",
                    "roberta-ft",
                    "albert",
                    "roberta"
                ]
            }
        }

        for exp in experiments:
            plot_finetuning_comparison(experiments[exp]['files'], args,
                                       model_names=experiments[exp]['model_names'])

    if args.plot_model_comparison:
        # Collect all experiments to plot
        experiments = {
            "twc-easy": {
                "files": [os.path.join("results/final/twc-easy", f) for f in sorted(os.listdir("results/final/twc-easy/"))]
            },
            "twc-medium": {
                "files": [os.path.join("results/final/twc-medium", f) for f in sorted(os.listdir("results/final/twc-medium/"))]
            },
            "twc-hard": {
                "files": [os.path.join("results/final/twc-hard", f) for f in sorted(os.listdir("results/final/twc-hard/"))]
            },
            "jericho":
            {
                "files": [os.path.join("results/final/jericho/zork1/", f) for f in os.listdir("results/final/jericho/zork1/")]
            }
            # "easy-no_tuning": {
            #     "files": [
            #         # 'results/albert+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         # 'results/mpnet+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_easy_self_self_plus_1runId_50steps.pkl',
            #         # 'results/xlnet+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl'
            #         # 'results/amr-lm+lm-encoder+no_tuning_iqa_3_runs_100_episodes_3_hsize_0.00_eps_easy_1_runId_50_steps.pkl',
            #     ]
            # },
            # "medium-no_tuning": {
            #     "files": [
            #         # 'results/albert+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         # 'results/mpnet+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_medium_self_self_plus_1runId_50steps.pkl',
            #         # 'results/xlnet+lm-encoder+no_tuning_iqa_3_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl'
            #     ]
            # },
            # "hard-no_tuning": {
            #     "files": [
            #         # 'results/albert+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         # 'results/mpnet+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_hard_self_self_plus_1runId_50steps.pkl',
            #         # 'results/xlnet+lm-encoder+no_tuning_iqa_3_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl'
            #     ]
            # },
            # "easy-fine_tuning": {
            #     "files": [
            #         'results/albert+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl',
            #         'results/sbert+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.20_eps_easy_1_runId_50_steps(1).pkl',
            #         'results/mpnet+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.20_eps_easy_1_runId_50_steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_easy_self_self_plus_1runId_50steps.pkl'
            #     ]
            # }
            # "fine-tuning": {
            #     "files": [
            #         'results/albert+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.50_eps_easy_22_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+mean_iqa_5_runs_100_episodes_3_hsize_0.20_eps_easy_1_runId_50_steps(1).pkl'
            #     ]
            # },
        }

        # model_names = sorted([os.path.basename(f).split('+')[0] for f in experiments['easy-no_tuning']['files']])

        for exp in experiments:
            print(">>  Plotting experiment: ", exp)
            plot_model_comparison(experiments[exp]['files'], args, order_names=True)
    elif args.plot_explore_exploit:
        experiments = {
            "roberta-easy":
            {
                "files": [os.path.join("results/final/twc-xtx-easy", f) for f in os.listdir("results/final/twc-xtx-easy/")] 
                # [
                #     'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
                #     'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_explore.pkl',
                #     'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_exploit.pkl'
                # ]
            },
            # "roberta-medium":
            # {
            #     "files": [
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_21_runId_50_steps_explore.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_21_runId_50_steps_exploit.pkl'
            # ]},
            # "roberta-hard":
            # {
            #     "files": [
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_21_runId_50_steps_explore(1).pkl',
            #         'results/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_21_runId_50_steps_exploit(1).pkl'
            # ]},
            # "hash-easy": {
            #     "files": [
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_explore(1).pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_exploit(1).pkl'
            #     ]
            # },
            # "hash-medium": {
            #     "files":[
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_13_runId_50_steps_explore(1).pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_13_runId_50_steps_exploit(1).pkl'
            #     ]
            # },
            # "hash-hard": {
            #     "files":[
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_13_runId_50_steps_explore(1).pkl',
            #         'results/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_13_runId_50_steps_exploit(1).pkl'
            #     ]
            # },
            # "simple-easy": {
            #     "files": [
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_easy_self_self_plus_1runId_50steps.pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_explore(2).pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_21_runId_50_steps_exploit.pkl'       
            #     ]
            # },
            # "simple-medium": {
            #     "files": [
            #         # 'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_medium_self_self_plus_1runId_50steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_medium_self_self_plus_1runId_50steps.pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_21_runId_50_steps_explore.pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_21_runId_50_steps_exploit.pkl'       
            #     ]
            # },
            # "simple-hard": {
            #     "files": [
            #         # 'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_hard_self_self_plus_1runId_50steps.pkl',
            #         'results/simple+iqa_glove_3runs_100episodes_3hsize_0.0eps_medium_self_self_plus_1runId_50steps.pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_21_runId_50_steps_explore.pkl',
            #         'results/simple+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_21_runId_50_steps_exploit.pkl'
            #     ]
            # },
            # "minilm-easy": {
            #     "files": [
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_explore.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_13_runId_50_steps_exploit.pkl'
            #     ]
            # },
            # "minilm-medium": 
            # {
            #     "files": [
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_13_runId_50_steps_explore.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_13_runId_50_steps_exploit.pkl'
            #     ]
            # },
            # "minilm-hard": 
            # {
            #     "files": [
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_13_runId_50_steps_explore.pkl',
            #         'results/minilm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_hard_13_runId_50_steps_exploit.pkl'
            #     ]
            # }
        }
        for exp in experiments:
            print(">>  Plotting experiment: ", exp)
            plot_explore_exploit(experiments[exp]['files'], args)
    else:
        plot_modes(files, args)
