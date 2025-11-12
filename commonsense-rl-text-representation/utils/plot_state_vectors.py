import pickle
import matplotlib.pyplot as plt
import os
from sklearn.decomposition import PCA
import numpy as np


base_dir = "results/state_vectors"

files = os.listdir(base_dir)
n=300
for f in files:
    orig_vectors = list()
    pert_vectors = list()
    fname = f.split(".")[0]
    model, pert = fname.split("_", 1)

    with open(os.path.join(base_dir, f), "rb") as fin:
        data = pickle.load(fin)
        for t in data[:n]:
            orig_vectors.append(t[0].flatten().cpu().numpy())
            pert_vectors.append(t[1].flatten().cpu().numpy())

        x = np.array(orig_vectors+pert_vectors)
        print(x.shape)
        x2d = PCA(n_components=2).fit_transform(x)

        labels = np.zeros(len(x2d))
        labels[len(x2d)//2:] = 1
    
        for xi, lbl in zip(x2d, labels):
            plt.scatter(*xi, color="blue" if lbl==0 else "red")
        plt.savefig(fname+".png")
        plt.close()

