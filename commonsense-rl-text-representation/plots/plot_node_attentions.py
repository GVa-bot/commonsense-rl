import pickle
from pathlib import Path
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import networkx as nx
import random
import operator
from utils.kg import draw_graph_colormap
sns.set(font_scale=2)


def softmax(x):
    return np.exp(x) / sum(np.exp(x))


def normalize(x):
    return x / sum(x)


if __name__ == '__main__':
    stats_path = Path(
        "stats_kg_coattn_cleanup_evolve_local+world_numberbatch_numberbatch_1runs_100episodes_3hsize_0.0eps_medium_self_self_plus_1runId_50steps.pkl")
    # stats_path = Path(
    #     "stats_kg_sparsecoattn_cleanup_evolve_local+world_numberbatch_numberbatch_1runs_100episodes_3hsize_0.0eps_newmedium_self_self_plus_5runId_50steps.pkl")
    with open(stats_path, "rb") as f:
        data = pickle.load(f)
    action_data = [stats for record in data for stats in record["data"]]

    # With Co attention on medium
    game = data[45]['data']
    game_last_step = game[16]
    node_att_wts = np.array(list(game_last_step['belief_node_attention_weights'].values()))
    node_names = np.array(list(game_last_step['belief_node_attention_weights'].keys()))
    sort_wts = node_att_wts.argsort()
    cnode_att_wts = np.array(list(game_last_step['commonsense_node_attention_weights'].values()))
    cnode_names = np.array(list(game_last_step['commonsense_node_attention_weights'].keys()))
    bg = game_last_step['belief_graph']
    cg = game_last_step['commonsense_graph']
    csort_wts = cnode_att_wts.argsort()
    templist = np.array([node_names[sort_wts], node_att_wts[sort_wts]])
    slist1 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}
    templist = np.array([cnode_names[csort_wts], cnode_att_wts[csort_wts]])
    clist1 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}

    game_last_step = game[17]
    node_att_wts = np.array(list(game_last_step['belief_node_attention_weights'].values()))
    node_names = np.array(list(game_last_step['belief_node_attention_weights'].keys()))
    sort_wts = node_att_wts.argsort()
    cnode_att_wts = np.array(list(game_last_step['commonsense_node_attention_weights'].values()))
    cnode_names = np.array(list(game_last_step['commonsense_node_attention_weights'].keys()))
    csort_wts = cnode_att_wts.argsort()
    templist = np.array([node_names[sort_wts], node_att_wts[sort_wts]])
    slist2 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}
    templist = np.array([cnode_names[csort_wts], cnode_att_wts[csort_wts]])
    clist2 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}

    game_last_step = game[18]
    node_att_wts = np.array(list(game_last_step['belief_node_attention_weights'].values()))
    node_names = np.array(list(game_last_step['belief_node_attention_weights'].keys()))
    sort_wts = node_att_wts.argsort()
    cnode_att_wts = np.array(list(game_last_step['commonsense_node_attention_weights'].values()))
    cnode_names = np.array(list(game_last_step['commonsense_node_attention_weights'].keys()))
    csort_wts = cnode_att_wts.argsort()
    templist = np.array([node_names[sort_wts], node_att_wts[sort_wts]])
    slist3 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}
    templist = np.array([cnode_names[csort_wts], cnode_att_wts[csort_wts]])
    clist3 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}

    # With Sparse Co attention on newmedium
    game = data[4]['data']
    # game_last_step = game[11]
    # node_att_wts = np.array(list(game_last_step['belief_node_attention_weights'].values()))
    # node_names = np.array(list(game_last_step['belief_node_attention_weights'].keys()))
    # sort_wts = node_att_wts.argsort()
    # cnode_att_wts = np.array(list(game_last_step['commonsense_node_attention_weights'].values()))
    # cnode_names = np.array(list(game_last_step['commonsense_node_attention_weights'].keys()))
    # csort_wts = cnode_att_wts.argsort()
    # templist = np.array([node_names[sort_wts], node_att_wts[sort_wts]])
    # slist11 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}
    # templist = np.array([cnode_names[csort_wts], cnode_att_wts[csort_wts]])
    # clist11 = {templist[0][i]: templist[1][i] for i in range(len(templist[0]))}