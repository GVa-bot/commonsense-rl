#!/usr/bin/env bash

runId=$1
exp_type=$2
diff_level=$3
nruns=1
neps=100
train_size=1
batch_size=${train_size}

python -u train_agent.py \
    --runid ${runId} \
    --game_dir ./games/${exp_type} \
    --game_name *.ulx \
    --nruns ${nruns} \
    --no_train_episodes ${neps} \
    --batch_size ${batch_size} \
    --hist_scmds_size 3 \
    --emb_loc ./embeddings/ \
    --word_emb_type glove \
    --egreedy_epsilon 0.0 \
    --agent_type knowledgeaware \
    --graph_type local+world \
    --graph_mode evolve \
    --graph_emb_type numberbatch \
    --kg_loc kg/conceptnet/kg.txt  \
    --difficulty_level ${diff_level} \
    --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ \
    --world_evolve_type khop+prune \
    --local_evolve_type self \
|& tee logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_output.txt