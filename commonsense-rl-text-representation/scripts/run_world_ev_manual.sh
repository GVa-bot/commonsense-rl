#!/usr/bin/env bash

runId=$1
diff_level=$2
nruns=1
neps=100
train_size=1
batch_size=${train_size}

python -u train_agent.py \
    --runid ${runId} \
    --game_dir ./games/iqa/ \
    --game_name *.ulx \
    --nruns ${nruns}  \
    --no_train_episodes ${neps} \
    --batch_size ${batch_size} \
    --hist_scmds_size 3 \
    --emb_loc ./embeddings/ \
    --word_emb_type glove \
    --egreedy_epsilon 0.0 \
    --agent_type knowledgeaware \
    --graph_type world \
    --graph_mode evolve \
    --graph_emb_type numberbatch \
    --kg_loc kg/conceptnet/kg.txt \
    --difficulty_level ${diff_level} \
    --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ \
    --world_evolve_type manual \
    --local_evolve_type self \
    --no_eval_episodes ${neps} \
|& tee logs/kg_run${runId}_glove_evolve_manual_world_${diff_level}_output.txt