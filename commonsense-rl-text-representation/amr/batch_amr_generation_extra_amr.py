
import traceback
import json
import tqdm
import pickle
import sys
import nltk.data
import os
from interruptingcow import timeout

def chunkIt(seq, num):
    avg = len(seq) / float(num)
    out = []
    last = 0.0
    while last < len(seq):
        out.append(seq[int(last):int(last + avg)])
        last += avg
    return out

# take input
chunk_id = int(sys.argv[1])
sentences_type = sys.argv[2]
dataset= sys.argv[3] # "cnn_dailymail"
write_chunk_id= int(sys.argv[4])

# with open("./DATA/global_statement.json") as main_file:
#     statements = json.load(main_file)
if dataset=="cnn_dailymail":
    load_filename = "/dccstor/subha1412/workspace/logical-text-gen/extra_amr/cnndm/{}_{}.pkl".format(sentences_type, dataset)
elif dataset=="xsum":
    load_filename = "/dccstor/subha1412/workspace/logical-text-gen/extra_amr/xsum/{}_{}.pkl".format(sentences_type, dataset)
else:
    raise NotImplementedError

with open(load_filename, 'rb') as main_file:
    statements = pickle.load(main_file)

print("Loaded {} sentences for parsing from {}".format(len(statements), load_filename))

chunk_size=10000
in_checkpoint = 'DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt'

print('chunk_id: ', chunk_id)

from transition_amr_parser.parse import AMRParser
parser = AMRParser.from_checkpoint(in_checkpoint)

amr_cache = {} #data
cache_file = f'./results/{dataset}/{sentences_type}/amr_cache_chunk_{write_chunk_id}_{sentences_type}.pkl'
num_failed = 0
os.makedirs(os.path.dirname(cache_file), exist_ok=True)
print("Writing to ", cache_file)

list_all_statements = []
for id, content in tqdm.tqdm(statements.items()):
    list_all_statements.append(content)
print('Total number of statements ', len(list_all_statements))


start = chunk_id*chunk_size
end = (chunk_id*chunk_size+chunk_size)
list_all_statements = list_all_statements[start:end]
print(f'This process will work from {start} to {end} and will save to {cache_file}, len(list_all_statements) = {len(list_all_statements)}')
tokenizer = nltk.data.load("tokenizers/punkt/english.pickle")

num_computed = 0
idx = 0
for content in tqdm.tqdm(list_all_statements):
    idx += 1
    print(f'Working on statement {idx}/{len(list_all_statements)}')
    try:
        if content in amr_cache:
            print(f'Skip {content[:100]}..., already parsed')
            continue

        batch = []
        sentences = tokenizer.tokenize(content)
        # print('split into ', sentences)
        for sent in sentences:
            if len(sent) > 500:
                sent = sent[:500]
            batch.append(sent.split())

        # batch = [content.split()]
        with timeout(60, exception=RuntimeError):
            annotations = parser.parse_sentences(batch, batch_size=len(batch))

        amr_cache[content] = annotations[0]
        num_computed += 1
        if len(amr_cache) % 100 == 0:
            with open(cache_file, "wb") as output_file:
                pickle.dump(amr_cache, output_file)
    except:
        traceback.print_exc(file=sys.stdout)
        num_failed += 1
    #     print("Time out error on ", idx)
    #     num_failed += 1
    # else:
    #     traceback.print_exc(file=sys.stdout)
    #     num_failed += 1

with open(cache_file, "wb") as output_file:
    pickle.dump(amr_cache, output_file)

print("Written to ", cache_file)
print('num_failed: ', num_failed)
print('num_computed: ', num_computed)
