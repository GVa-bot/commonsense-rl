#!/usr/bin/env bash

# ./run_lm_experiments_no_tuning.sh <lm> <runId> <epsilon> <nruns> <game_name> 

# Default is running the game on Zork experience.

lm=${1:-'roberta'}
runId=${2:-1}  # second argument or defaults to 1
diff_level='zork1'
name="$lm-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=${4:-1}
ngpucores="4+1" #"16+1"
# game_name=${5:-'zork1.z5'}
neps=${7:-100}
batch_size=8
egreedyEpsilon=${3:-0}  # 3rd argument or defaults to 0.05
evalFrequency=10
scorerType=${6:-'lm-encoder'}
pooling="mean"
seed=$runId
queue="x86_24h"
game_dir=${8:-'./games/jericho'}

training_size=${10:-1}
max_steps=100000

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

declare -a game_names=("enchanter.z3" "inhumane.z5" "library.z5" "ludicorp.z5")
# ("balances.z5" "deephome.z5" "detective.z5" "dragon.z5") 
# "enchanter.z3" "inhumane.z5" "library.z5" "ludicorp.z5" "omniquest.z5" "pentari.z5" "zork1.z5" "zork3.z5")


for game_name in "${game_names[@]}"
do
    
    name="$lm-$game_name-$runId"
    echo "$name"
    scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size  -r v100"
    # scheduler="srun -t $time --gres=gpu:$gpus --mail-user=$mail_user --mail-type=$mail_type "

    ${scheduler} -out logs/${lm}_${game_name}_run_${runId}_output.txt  \
        python -u language_aware_agent.py --runid $runId \
            --game_dir "$game_dir" --game_name "$game_name" \
            --nruns $nruns --verbose \
            --emb_type "$lm" \
            --no_train_episodes $neps --batch_size $batch_size \
            --max_train_steps $max_steps \
            --difficulty_level ${diff_level} \
            --default_pooling $pooling \
            --egreedy_epsilon $egreedyEpsilon --seed $seed \
            --eval_frequency $evalFrequency \
            --scorer_type $scorerType
done