from embeddings.sentence_encoders import SentenceEncoder
import torch
from scipy.spatial.distance import cosine
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
import argparse


def encode_token(token, encoder):
    encoded_input = encoder.encode_input(token)
    with torch.no_grad():
        model_output = encoder.model(**encoded_input)

    embeddings = model_output[0].numpy()[0]
    # print("emb", embeddings.shape)
    # print(encoded_input['input_ids'])
    # print(encoder.tokenizer.convert_ids_to_tokens(encoded_input['input_ids'][0]))
    # x = np.mean(embeddings[0][1:len(embeddings[0])-1])
    x = np.mean(embeddings[1:len(embeddings)-1], axis=0)
    # print("X", x.shape)
    return x


if __name__ == "__main__":
    # matplotlib.rcParams.update({'font.size': 12})


    parser = argparse.ArgumentParser()
    parser.add_argument("--input_trained", type=str, help="Path to LM weights",
                        default="saved_models/2022/roberta+lm-encoder+fine_tuning_jericho_3_runs_100_episodes_3_hsize_0.00_eps_zork1_13_runId_50_steps_zork1.z5(2).lm.pt")
    parser.add_argument("--metric", type=str, default="euclidean", help="TSNE metric")
    parser.add_argument("--method", default="pca", choices=["pca", "tsne"], help="Decomposition method")
    parser.add_argument("--fontsize", type=int, default=20, help="Font size of plots")
    parser.add_argument("--markersize", type=int, default=14, help="Size of markers")
    parser.add_argument("--words", type=str, nargs="+", help="Words to plot",
                        default=['window', 'chicken', 'egg', 'nest', 'house', 'kitchen',
                                 'door', 'sword', 'bloody axe', 'carpet', 'rope'])

    args = parser.parse_args()
    print("Loading base model...")
    base_encoder = SentenceEncoder(model_name='sentence-transformers/all-distilroberta-v1', device="cpu")

    print("Loading trained model...")
    trained_path = args.input_trained
    weights = torch.load(trained_path, map_location="cpu")
    trained_encoder = SentenceEncoder(model_name='sentence-transformers/all-distilroberta-v1', device="cpu")
    trained_encoder.model.load_state_dict(weights)

    # targets = [['attic'], ['behind house'], ["bird's nest"], ['bloody axe'], ['brass lantern'], ['carpet'], ['cellar'], \
    #             ['clove garlic'], ['cretin'], ['door'], ['forest path'], ['jewel-encrusted egg'], ['kitchen'], ['kitchen table'], \
    #             ['living '], ['mailbox'], ['nasty knife'], ['house'], ['rope'], ['sword'], ['table'], ['trap door'], \
    #             ['troll'], ['trophy case'], ['up a tree'], ['wooden door']]

    # targets = [['window'], ['apple'], ['chicken'], ['egg'], ['nest'], ['computer'], ['house'], ['kitchen'], ['door'], \
    #             ['sword'], ['bloody axe'], ['carpet'], ['rope']]

    targets = [[w] for w in args.words]

    ### Compute some sanity check distances
    xb_0 = base_encoder(['chicken'])["embeddings"].numpy().flatten()
    xb_1 = base_encoder(['egg'])["embeddings"].numpy().flatten()   

    xt_0 = trained_encoder(['chicken'])["embeddings"].numpy().flatten()
    xt_1 = trained_encoder(['egg'])["embeddings"].numpy().flatten()

    print("  - chicken-egg distances")
    print("     base:", cosine(xb_0, xb_1))
    print("     trained:", cosine(xt_0, xt_1))

    pca = PCA(n_components=2)
    tsne = TSNE(n_components=2, metric=args.metric)

    x_base = list()
    x_trained = list()

    fig_base, ax_base = plt.subplots()
    fig_trained, ax_trained = plt.subplots()

    for t in targets:
        # x_0 = base_encoder(t)["embeddings"].numpy().flatten()
        # x_1 = trained_encoder(t)["embeddings"].numpy().flatten()      
        x_0 = encode_token(t, base_encoder)
        x_1 = encode_token(t, trained_encoder)

        x_base.append(x_0)
        x_trained.append(x_1)

        print("%s - %.3f" % (t, cosine(x_0, x_1)))
    
    if args.method == 'pca':
        x_base_2d = PCA(n_components=2).fit_transform(x_base)
        x_trained_2d = PCA(n_components=2).fit_transform(x_trained)
    elif args.method == 'tsne':
        x_base_2d = TSNE(n_components=2).fit_transform(x_base)
        x_trained_2d = TSNE(n_components=2).fit_transform(x_trained)

    fontsize=args.fontsize
    s=args.markersize

    for i, w in enumerate(targets):
        word = w[0]
        ax_base.scatter(*x_base_2d[i], s=s, color='dodgerblue', label='base')
        if word in {"kitchen", "bloody axe"}:
            ax_base.annotate(word, x_base_2d[i], fontsize=fontsize, weight="bold")
        else:
            if word ==  "house":  # manually fix example
                ax_base.annotate(word, x_base_2d[i]+np.array([0, -1]), fontsize=fontsize)
            elif word == "door":
                ax_base.annotate(word, x_base_2d[i]+np.array([0, -0.9]), fontsize=fontsize, annotation_clip=False)
            else:
                ax_base.annotate(word, x_base_2d[i], fontsize=fontsize)
        
        ax_trained.scatter(*x_trained_2d[i], s=s, color='orange', label='finetuned')
        if word in {"kitchen", "bloody axe"}:
            # ax_trained.scatter(*x_trained_2d[i], color='orange', s=12, facecolor=None)
            ax_trained.annotate(word, x_trained_2d[i], fontsize=fontsize, weight="bold")
        else:
            ax_trained.annotate(word, x_trained_2d[i], fontsize=fontsize)
    
    # ax_base.get_xaxis().set_ticks([])
    # ax_trained.get_xaxis().set_ticks([])
    # ax_base.get_yaxis().set_ticks([])
    # ax_trained.get_yaxis().set_ticks([])

    # ax_trained.set_xlabel('')
    # ax_trained.set_ylabel('')

    # ax_base.set_xlabel('')
    # ax_base.set_ylabel('')

    # ax_base.tick_params(axis='both', which='both', bottom=False, top=False, 
    #                     left=False, right=False,
    #                     labelbottom=False)
    # ax_trained.tick_params(axis='both', which='both', bottom=False, top=False, 
    #                        left=False, right=False,
    #                        labelbottom=False)

    left, right = ax_base.get_xlim()
    ax_base.set_xlim((left, right*1.9))
    ax_base.set_xticks([])
    ax_base.set_yticks([])
    ax_base.axis("off")

    left, right = ax_trained.get_xlim()
    ax_trained.set_xlim((left, right*1.3))
    ax_trained.set_xticks([])
    ax_trained.set_yticks([])
    ax_trained.axis("off")

    # plt.tight_layout()
    fig_base.tight_layout()
    fig_base.savefig('2d_words_base.pdf')
    
    fig_trained.tight_layout()
    fig_trained.savefig('2d_words_trained.pdf')
    

    # for t in targets:
    #     x_base = base_encoder(t)["embeddings"].numpy().flatten()
    #     x_trained = trained_encoder(t)["embeddings"].numpy().flatten()
    #     # x_base = encode_token(t, base_encoder).numpy().flatten()
    #     # x_trained = encode_token(t, trained_encoder).numpy().flatten()
       
    #     print(t, "cosine dist: ", cosine(x_base, x_trained))

    #     x.append(x_base)
    #     words.append(t)
    #     labels.append('base')

    #     x.append(x_trained)
    #     words.append(t)
    #     labels.append('trained')
    
    # x = np.array(x)
    # x_2d = pca.fit_transform(x)
    # # x_2d = tsne.fit_transform(x)

    # for p, w, l in zip (x_2d, words, labels):
    #     w = w[0]
    #     plt.scatter(*p, color='red' if l=='base' else 'blue')
    #     plt.annotate(w, p)  

    # plt.savefig('2d_words.pdf')     


    print("Done.")
