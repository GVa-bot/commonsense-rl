#!/usr/bin/env bash

# ./run_exp.sh diff_level run_id
# ./run_baselines.sh easy 1

runId=$2
diff_level=$1
name="bert/gpt2-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=1
ngpucores="32+1" #"16+1"
neps=100
batch_size=1
queue="x86_7d"
scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"

echo "Experiments on BERT/GPT2 + Simple/World"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level


${scheduler} -out logs/simple_run${runId}_bert_${diff_level}_output.txt  \
python -u train_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns \
    --no_train_episodes $neps --no_eval_episodes $neps --batch_size $batch_size --hist_scmds_size 3 \
    --emb_loc ./embeddings/ --word_emb_type bert \
    --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level}

${scheduler} -out logs/kg_run${runId}_bert_evolve_world_${diff_level}_output.txt  \
python -u train_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns  \
    --no_train_episodes $neps --no_eval_episodes $neps --batch_size $batch_size --hist_scmds_size 3 \
    --emb_loc ./embeddings/ --word_emb_type bert \
    --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve \
    --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
    --world_evolve_type self_plus --local_evolve_type self

${scheduler} -out logs/simple_run${runId}_gpt2_${diff_level}_output.txt  \
python -u train_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns \
    --no_train_episodes $neps --no_eval_episodes $neps --batch_size $batch_size --hist_scmds_size 3 \
    --emb_loc ./embeddings/ --word_emb_type gpt2 \
    --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level}

${scheduler} -out logs/kg_${exp_type}_run${runId}_gpt2_evolve_world_${diff_level}_output.txt  \
python -u train_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns  \
    --no_train_episodes $neps --no_eval_episodes $neps --batch_size $batch_size --hist_scmds_size 3 \
    --emb_loc ./embeddings/ --word_emb_type gpt2 \
    --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve \
    --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
    --world_evolve_type self_plus --local_evolve_type self
