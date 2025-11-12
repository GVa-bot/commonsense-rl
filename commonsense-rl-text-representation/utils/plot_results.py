import io
import numpy as np
import pandas as pd
import pickle
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import math

sns.set(style="whitegrid")

mode=''
# mode='test'
# plot_metric = 'scores_runs'
# plot_metric = 'moves_runs'
plot_metric = 'trainscores_runs'
plot_metric = 'trainmoves_runs'
ylabel_name = 'score'
difficulty = 'easy'
agent_names = ['Simple-GloVe', 'SBERT-Mean-Pooling']


# Easy results
f_simple = 'results/simple_iqa_glove_10runs_100episodes_3hsize_0.0eps_easy_self_self_plus_1runId_50steps_train_results(19).pkl'
f_simple = 'results/sbert+lm-encoder+no_tuning_iqa_1_runs_100_episodes_3_hsize_0.75_eps_easy_2_runId_50_steps_train_results.pkl'
f_mod1 = 'results_ccc/sbert+lm-encoder+mean_iqa_1_runs_100_episodes_3_hsize_0.75_eps_easy_2_runId_50_steps_train_results.pkl'

# # Medium results
# f_simple = 'results/simple_iqa_glove_1runs_100episodes_3hsize_0.0eps_medium_self_self_plus_0runId_50steps_train_results(1).pkl'
# f_mod1 = 'results_ccc/sbert+lm-encoder+mean_iqa_1_runs_100_episodes_3_hsize_0.75_eps_medium_2_runId_50_steps_train_results.pkl'

# Hard results
# f_simple = ''

simple_result = pickle.load(open(f_simple, 'rb'))
modified_result = pickle.load(open(f_mod1, 'rb'))

axis = 1


if mode == 'test':
    plot_metric = mode + '_' + plot_metric

simple_scn =  np.mean(np.array(simple_result[plot_metric]), axis=axis)
modified_scn = np.mean(np.array(modified_result[plot_metric]), axis=axis)

i_range = np.arange(1, len(simple_scn)+1)
# Get the cumulative (rolling) average
simple_moving_avg = np.zeros_like(simple_scn)
modified_moving_avg = np.zeros_like(modified_scn)

# Moving average window
window=20
for i in range(len(simple_moving_avg)):
    simple_moving_avg[i] = np.mean(simple_scn[max(0, i-window):i+1])
    modified_moving_avg[i] = np.mean(modified_scn[max(0, i-window):i+1])

simple_scn = simple_moving_avg
modified_scn = modified_moving_avg

simple_std =  stats.sem(np.array(simple_result[plot_metric]), axis=axis)
modified_std = stats.sem(np.array(modified_result[plot_metric]), axis=axis)

if len(simple_scn) > len(modified_scn):
    simple_scn = simple_scn[: len(modified_scn)]
    simple_std = simple_std[: len(modified_scn)]

results_scn=np.array([simple_scn,modified_scn])
results_std=np.array([simple_std,modified_std])
    
xval = list(range(simple_scn.size))
yval=np.transpose(results_scn)
# yval=np.transpose(np.array([simple_scn, modified_wokb_scn,modified_scn,modified_complex_scn,modified_conceptnet_55_ppmi_scn,modified_numbatchall_scn]))

# data = pd.DataFrame(yval,xval,columns=["Simple","Modified Agent","KnowledgeableAware Agent (Numberbatch)","Knowledgeable Agent (Complex)"])
data = pd.DataFrame(yval,xval,columns=agent_names)


sns.lineplot(data=data, palette="tab10", linewidth=2,estimator="mean", ci="sd", n_boot=1000,
             sort=True, err_style="band")

plt.fill_between(xval, simple_scn-simple_std, simple_scn+simple_std, alpha=.2)
# plt.fill_between(xval, modified_wokb_scn-modified_wokb_std, modified_wokb_scn+modified_wokb_std, alpha=.2)
plt.fill_between(xval, modified_scn-modified_std, modified_scn+modified_std, alpha=.2)
# plt.fill_between(xval, modified_complex_scn-modified_complex_std, modified_complex_scn+modified_complex_std, alpha=.2)



plt.xlabel("Episodes")

if plot_metric == 'scores_runs' or plot_metric == 'trainscores_runs':
    plt.ylabel("Score")
elif plot_metric == 'moves_runs' or plot_metric == 'trainmoves_runs':
    plt.ylabel("Num. Moves")
else:
    plt.ylabel(ylabel_name)

plt.title("Game : Kitchen Cleanup (%s)" % difficulty)

results_ofile = io.open(plot_metric + '_results_%s.pdf' % (difficulty),'wb')
plt.savefig(results_ofile, format='pdf', dpi=300)

