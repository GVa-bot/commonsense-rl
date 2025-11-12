
import traceback
import json
import tqdm
import pickle
import sys
import nltk.data


sentences_type = sys.argv[1]

dataset="cnn_dailymail"
chunk_size=10000

# Load all the articles and the references
load_filename = "./DATA/{}_{}.pkl".format(sentences_type, dataset)
with open(load_filename, 'rb') as main_file:
    statements = pickle.load(main_file)
print("Loaded {} sentences for parsing from {}".format(len(statements), load_filename))

# Load all the ids from the text
ids_load_filename = "./DATA/all_ids_{}.json".format(dataset)
with open(ids_load_filename, 'rb') as fp:
    split_ids = json.load(fp)
for split in ['train', 'validation', 'test']:
    print("Split: ", split)
    print("Length :", len(split_ids[split]))


list_all_statements = []
ids_2_chunk = {'train': {}, 'test': {}, 'validation': {}}
all_chunks_in_split = {'train': [], 'test': [], 'validation': []}
cnt=0
for id, content in tqdm.tqdm(statements.items()):
    chunk_num = (cnt//chunk_size)
    if id in split_ids['train']:
        ids_2_chunk['train'][id]=chunk_num
        all_chunks_in_split['train'].append(chunk_num)
    elif id in split_ids['validation']:
        ids_2_chunk['validation'][id]=chunk_num
        all_chunks_in_split['validation'].append(chunk_num)
    elif id in split_ids['test']:
        ids_2_chunk['test'][id]=chunk_num
        all_chunks_in_split['test'].append(chunk_num)
    else:
        print("{} id not found...")
        sys.exit(1)
    cnt+=1

for split in ['train', 'validation', 'test']:
    ids_2_chunk[split]['all_ids']=split_ids[split]
    ids_2_chunk[split]['all_chunk_ids']=list(set(all_chunks_in_split[split]))

    print("All chunk ids for {}: {}".format(split, ids_2_chunk[split]['all_chunk_ids']))

with open("./DATA/chunk_ids_{}.json".format(dataset), "w") as fp:
    json.dump(ids_2_chunk, fp)