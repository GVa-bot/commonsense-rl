"""
When results are split into multiple dataframes, use this script to merge them into a single one.
"""

import pandas as pd

files = [
    "results/stages_1_2/xlnet+lm-encoder+no_tuning_iqa_1_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl",
    "results/stages_1_2/xlnet+lm-encoder+no_tuning_iqa_1_runs_100_episodes_3_hsize_0.00_eps_hard_1_runId_50_steps.pkl",
    "results/stages_1_2/xlnet+lm-encoder+no_tuning_iqa_1_runs_100_episodes_3_hsize_0.00_eps_hard_2_runId_50_steps.pkl"
    ]

output_file = "results/final/twc-hard/xlnet+lm-encoder+no_tuning_iqa_%d_runs_100_episodes_3_hsize_0.00_eps_hard_0_runId_50_steps.pkl" % len(files)


# files = [
#     "results/amr-lm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_1_runId_50_steps(3).pkl",
#     "results/amr-lm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_2_runId_50_steps.pkl",
#     "results/amr-lm+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_easy_3_runId_50_steps.pkl"
# ]

# output_file = "results/amr-lm+lm-encoder+no_tuning_iqa_3_runs_100_episodes_3_hsize_0.00_eps_easy_1_runId_50_steps.pkl"

dfs = [pd.read_pickle(f) for f in files]

df = pd.concat(dfs)
df.to_pickle(output_file)

