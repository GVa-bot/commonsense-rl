from embeddings.sentence_encoders import SentenceEncoder
import torch
from scipy.spatial.distance import cosine
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
import matplotlib.pyplot as plt
import numpy as np
import pickle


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

    print("Loading base model...")
    base_encoder = SentenceEncoder(model_name='sentence-transformers/all-distilroberta-v1', device="cpu")

    print("Loading trained model...")
    trained_path = "saved_models/roberta+lm-encoder+fine_tuning_jericho_3_runs_100_episodes_3_hsize_0.00_eps_zork1_13_runId_50_steps_zork1.z5(2).lm.pt"
    weights = torch.load(trained_path, map_location="cpu")
    trained_encoder = SentenceEncoder(model_name='sentence-transformers/all-distilroberta-v1', device="cpu")
    trained_encoder.model.load_state_dict(weights)

    with open('results/observations/walkthrough-zork1.txt', 'rb') as fin:
        observations = pickle.load(fin)
    
    pca = PCA(n_components=2)
    tsne = TSNE(n_components=2, metric='cosine')

    x_base = list()
    x_trained = list()

    fig_base, ax_base = plt.subplots()
    fig_trained, ax_trained = plt.subplots()

    for i, obs in observations:
        # x_0 = base_encoder(t)["embeddings"].numpy().flatten()
        # x_1 = trained_encoder(t)["embeddings"].numpy().flatten()      
        # x_0 = encode_token(t, base_encoder)
        # x_1 = encode_token(t, trained_encoder)
        print(obs)
        x_0 = base_encoder.encode(obs)['embeddings'].numpy().flatten()
        x_1 = trained_encoder.encode(obs)['embeddings'].numpy().flatten()

        x_base.append(x_0)
        x_trained.append(x_1)

        print("%s - %.3f" % (i, cosine(x_0, x_1)))
    
    # x_base_2d = PCA(n_components=2).fit_transform(x_base)
    # x_trained_2d = PCA(n_components=2).fit_transform(x_trained)

    x_base_2d = TSNE(n_components=2).fit_transform(x_base)
    x_trained_2d = TSNE(n_components=2).fit_transform(x_trained)

    for i, w in enumerate(obs):
        # word = w[0]
        ax_base.scatter(*x_base_2d[i], color='dodgerblue' if i<40 else 'gray', label='base')
        # ax_base.annotate(i, x_base_2d[i])

        ax_trained.scatter(*x_trained_2d[i], color='firebrick' if i<40 else 'gray', label='finetuned')
        # ax_trained.annotate(i, x_trained_2d[i])
    
    ax_trained.set_xlabel('C1')
    ax_trained.set_ylabel('C2')

    ax_base.set_xlabel('C1')
    ax_base.set_ylabel('C2')

    fig_base.savefig('2d_obs_base.pdf')
    fig_trained.savefig('2d_obs_trained.pdf')

    print("Done.")
