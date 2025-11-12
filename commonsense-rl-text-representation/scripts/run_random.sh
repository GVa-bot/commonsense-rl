#!/usr/bin/env bash

# ./run_random.sh 1 'cleanup' 'easy'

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
    --emb_loc ./embeddings/ \
    --word_emb_type glove  \
    --agent_type random \
    --difficulty_level ${diff_level} \
|& tee logs/random_${exp_type}_run${runId}_glove_${diff_level}_output.txt
