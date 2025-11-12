#!/usr/bin/env bash

# ./run_exp.sh diff_level run_id
# ./run_baselines.sh easy 1

runId=$2
diff_level=$1
name="sbert-weighted-mean-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=5
ngpucores="32+1" #"16+1"
neps=100
batch_size=8
egreedyEpsilon=0.20
evalFrequency=10
pooling="weighted_mean"
seed=$runId
queue="x86_24h"
scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

${scheduler} -out logs/sbert_${pooling}_run${runId}_${diff_level}_output.txt  \
python -u language_aware_agent.py --runid $runId --game_dir ./games/iqa --game_name *.ulx --nruns $nruns --verbose \
    --no_train_episodes $neps --batch_size $batch_size \
    --difficulty_level ${diff_level} \
    --train_lm --train_and_test \
    --default_pooling $pooling \
    --egreedy_epsilon $egreedyEpsilon --seed $seed --eval_frequency $evalFrequency \