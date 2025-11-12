import argparse
import pandas as pd


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=str, help="Path to input pkl")

    args = parser.parse_args()


    df = pd.read_pickle(args.input)

    df_train = df[(df['modes']=='train')].copy()
    df_valid = df[df['modes']=='valid'].copy()
    df_test = df[df['modes']=='test'].copy()

    print(df)

    print(df.columns)

    episode_scores = df_train.groupby(['no_episodes'])
    print(episode_scores['norm_scores'].mean().max())