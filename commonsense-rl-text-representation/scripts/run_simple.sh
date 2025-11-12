#!/usr/bin/env bash

runId=$1
exp_type=$2
diff_level=$3
nruns=3
neps=100
train_size=1
batch_size=${train_size}

# Job infos
project='twc'
mem_size="32g"
ngpucores="32+1" #"16+1"
queue="x86_24h"
name="simple-$diff_level-$runId"

scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"

${scheduler} -out logs/simple_run${runId}_${diff_level}_output.txt  \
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
    --egreedy_epsilon 0.0  \
    --agent_type simple \
    --difficulty_level ${diff_level} \
# |& tee logs/simple_${exp_type}_run${runId}_glove_${diff_level}_output.txt