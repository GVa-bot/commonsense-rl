
import traceback
import re
import os
import tqdm
import pickle
import sys
import nltk.data
import numpy as np
from utils import protected_tokenizer

def preprocesstext(s_in):
    chars = '''({[.,!?"'-:;$]})'''
    s=s_in
    for c in chars:
        s=s.replace(c, f' {c} ')
    s = re.sub('\s{2,}', ' ', s)
    s = s.replace("' s", "'s")
    return s

# Take input from the user
chunk_id = int(sys.argv[1])
sentences_type = sys.argv[2]
dataset= sys.argv[3] # "cnn_dailymail"
tokenizer_choice= sys.argv[4] # jamr, manual, none
chunk_size=10000

# Load the AMR model
in_checkpoint = 'DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt'
from transition_amr_parser.parse import AMRParser
parser = AMRParser.from_checkpoint(in_checkpoint)

tokenizer = nltk.data.load("tokenizers/punkt/english.pickle")

for split in ['train', 'validation', 'test']:
    load_filename = "../logical-text-gen/data/{}_{}_split_{}.pkl".format(sentences_type, dataset, split)
    with open(load_filename, 'rb') as main_file:
        statements = pickle.load(main_file)

    print("Loaded {} sentences for parsing from {}".format(len(statements), load_filename))
    print('chunk_id: ', chunk_id)

    # Save the AMRs
    amr_cache = {} 
    cache_file = f'/dccstor/nsllm/research/amr_tokenizer_{tokenizer_choice}/{dataset}/{sentences_type}/{split}/amr_cache_chunk_{chunk_id}_{sentences_type}.pkl'
    num_failed = 0
    os.makedirs(os.path.dirname(cache_file), exist_ok=True)

    # Load the existing cache file if it exists
    if os.path.exists(cache_file):
        with open(cache_file, 'rb') as main_file:
            amr_cache = pickle.load(main_file)

    list_all_statements = []
    list_all_ids = []
    for id, content in tqdm.tqdm(statements.items()):
        list_all_statements.append(content)
        list_all_ids.append(id)
    print('Total number of statements ', len(list_all_statements))

    max_chunk_id = int(np.ceil((1.*len(list_all_statements))/chunk_size))
    if chunk_id>=max_chunk_id:
        print(f"Max chunk size for {split} is: ", max_chunk_id)
        print(f"Skipping {chunk_id}...")
        break
    start = chunk_id*chunk_size
    end = (chunk_id*chunk_size+chunk_size)
    list_all_statements = list_all_statements[start:end]
    list_all_ids = list_all_ids[start:end]
    print(f'This process will work from {start} to {end} and will save to {cache_file}, len(list_all_statements) = {len(list_all_statements)}')

    num_computed = 0
    idx = 0
    for content, id in tqdm.tqdm(zip(list_all_statements, list_all_ids)):
        idx += 1
        print(f'Working on statement {idx}/{len(list_all_statements)}')
        try:
            if tokenizer_choice=='manual':
                sent = preprocesstext(sent)
            if id in amr_cache:
                print(f'Skip {content[:100]}..., already parsed')
                continue
            batch = []
            sentences = tokenizer.tokenize(content)
            for sent in sentences:
                if len(sent) > 500:
                    sent = sent[:500]
                if tokenizer_choice=='jamr':
                    tokenized_str, _ = protected_tokenizer(sent)
                    batch.append(tokenized_str)
                else:
                    batch.append(sent.split())

            annotations = parser.parse_sentences(batch, batch_size=len(batch))
            amr_cache[id] = (content, annotations[0])
            num_computed += 1
            if len(amr_cache) % 100 == 0:
                with open(cache_file, "wb") as output_file:
                    pickle.dump(amr_cache, output_file)
        except:
            traceback.print_exc(file=sys.stdout)
            num_failed += 1

    with open(cache_file, "wb") as output_file:
        pickle.dump(amr_cache, output_file)
    print('num_failed: ', num_failed)
    print('num_computed: ', num_computed)
