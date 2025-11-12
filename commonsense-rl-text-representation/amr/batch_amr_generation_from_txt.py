import traceback
import json
import tqdm
import pickle
import sys
import nltk.data
import os
from utils import read_file, save2file
import re
from utils import protected_tokenizer

# def preprocesstext(s_in):
#     s = re.sub('([.,!?":;])', r' \1 ', s_in)
#     # s = re.sub('({[.,!?"-:;$]})', r' \1 ', s_in)
#     s = re.sub('\s{2,}', ' ', s)
#     return s

def preprocesstext(s_in):
    chars = '''({[.,!?"'-:;$]})'''
    s=s_in
    for c in chars:
        s=s.replace(c, f' {c} ')
    s = re.sub('\s{2,}', ' ', s)
    s = s.replace("' s", "'s")
    return s

# take input
txt_filename = sys.argv[1]
use_abcd_fix = bool(int(sys.argv[2]))
tokenizer_choice = sys.argv[3] # can be 'jamr', 'manual', 'none'
list_all_statements = read_file(txt_filename)

print("Loaded {} sentences for parsing from {}".format(len(list_all_statements), txt_filename))

chunk_size=10000
in_checkpoint = 'DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt'


from transition_amr_parser.parse import AMRParser
parser = AMRParser.from_checkpoint(in_checkpoint)

amr_cache = {} #data
cache_file, file_extension = os.path.splitext(txt_filename)
cache_file = cache_file+'.amr'
# cache_file = cache_file.replace('dmahaja', 'prediction_amr')
# cache_file = cache_file.replace('dmahaja', 'prediction_amr_cleaned')
cache_file = cache_file.replace('dmahaja', 'prediction_amr_jamr')

os.makedirs(os.path.dirname(cache_file), exist_ok=True)

num_failed = 0


print('Total number of statements ', len(list_all_statements))
print("Saving AMRs to ", cache_file)
tokenizer = nltk.data.load("tokenizers/punkt/english.pickle")

num_computed = 0
idx = 0
prev_speaker=""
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
            if tokenizer_choice=='manual':
                sent = preprocesstext(sent)
            if use_abcd_fix:
                if "<agent>" in sent:
                    prev_speaker="agent says"
                    sent = sent.replace("<agent>", "agent says")
                elif "<user>" in sent:
                    prev_speaker="user says"
                    sent = sent.replace("<user>", "user says")
                else:
                    sent=prev_speaker+" "+sent

            if len(sent) > 500:
                sent = sent[:500]
            
            # The tokenizer used here for the 97% JAMR case
            if tokenizer_choice=='jamr':
                tokenized_str, _ = protected_tokenizer(sent)
                print('Using JAMR: ', tokenized_str)
                batch.append(tokenized_str)
            else:
                batch.append(sent.split())
                if tokenizer_choice=='manual':
                    print('Using manual: ', sent.split())

        # batch = [content.split()]
        annotations = parser.parse_sentences(batch, batch_size=len(batch))

        amr_cache[content] = annotations[0]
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
