#!/usr/bin/env bash

# ./run_shuffle_tests.sh <input model (.pt)> <runId> <diff> <perturbation>

# Default is running the game on the IQA experience.

input_model=$1
runId=${2:-999}  # second argument or defaults to 999
difficulty_level=${3:-'easy'}
perturb=${4:-'none'}
name="$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=5
ngpucores="32+1" #"16+1"
neps=${7:-100}
batch_size=1
evalFrequency=${5:-10}
scorerType=${6:-'lm-encoder'}
pooling="mean"
seed=$runId
queue="x86_24h"
game_dir=${8:-'./games/iqa'}
game_name=${9:-'*.ulx'}

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

name="pert_test-$perturb-$diff_level-$runId"
echo "$name"
scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"

# ${scheduler} -out logs/pert_test_$perturb_${scorerType}_run${runId}_${diff_level}_output.txt  \
python -u perturbation_tests.py \
$input_model \
--game_dir "$game_dir" --game_name "$game_name" \
--difficulty_level "$difficulty_level" \
--batch_size "$batch_size" \
--perturbation $perturb \
--shuffle_obs \
--verbose
