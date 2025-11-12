import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os


sns.set(style='whitegrid', font_scale=1.5, color_codes=True, context='paper')

base_dir = "results/paraphrasing"
output_dir = "images/paraphrasing"

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

print(os.listdir(base_dir))

files = [os.path.join(base_dir, f) for f in os.listdir(base_dir)]

dfs = [pd.read_csv(f) for f in files]

for i, df in enumerate(dfs):
    x_test = df[df['split'] == 'test']['cosine_similarity']
    x_valid = df[df['split'] == 'valid']['cosine_similarity']
    x_train = df[df['split'] == 'train']['cosine_similarity']
    sns.distplot(x_train, kde=True, norm_hist=True, label='train')
    sns.distplot(x_test, kde=True, norm_hist=True, label='test')

    model = files[i].rsplit("+")[-1].split(".")[0]
    plt.title(model)    
    plt.legend()
    plt.savefig(os.path.join(output_dir, model+".pdf"))
    plt.close()
# for i, f in enumerate(files):
#     with open(f) as fin:
#         x = np.array(fin.readline().strip().split(','), dtype=float)
#     sns.distplot(x, label=labels[i], kde=True, norm_hist=True, color=colors[i])
#     # sns.kdeplot(x, label=labels[i])
#     plt.xlabel('cosine similarity')
#     plt.ylabel('count')
#     plt.legend()
#     plt.show()
