#!/usr/bin/env bash

# RUN THIS SCRIPT WITH `SBATCH`

#SBATCH --mail-user=gouvem@rpi.edu
#SBATCH --mail-type=end,fail
#SBATCH -n 1
#SBATCH --time=06:00:00
#SBATCH --gres=gpu:4

# ./run_lm_experiments_no_tuning.sh <lm> <runId> <epsilon> <nruns> <game_name> 

# Default is running the game on Zork experience.

lm=$1
runId=${2:-1}  # second argument or defaults to 1
diff_level='zork1'
name="$lm-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=${4:-3}
ngpucores="32+1" #"16+1"
neps=${7:-100}
batch_size=1
egreedyEpsilon=${3:-0}  # 3rd argument or defaults to 0.05
evalFrequency=10
scorerType=${6:-'lm-encoder'}
pooling="mean"
seed=$runId
queue="x86_24h"
game_dir=${8:-'./games/jericho'}
game_name=${5:-'zork1.z5'}
training_size=${10:-1}
max_steps=100000

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

source ~/barn/miniconda3/etc/profile.d/conda.sh 
conda activate ~/barn/cs-env/

time=600  # Time in minutes
gpus=1  # No. of gpus
mail_user='gouvem@rpi.edu'
mail_type=end,fail
n=1

name="$lm-$diff_level-$runId"
echo "$name"
# scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"
scheduler="srun -t $time --gres=gpu:$gpus --mail-user=$mail_user --mail-type=$mail_type "


${scheduler} -o logs/${lm}_${scorerType}_run${runId}_${diff_level}_explore-only_output.txt  \
python language_aware_agent.py --runid $runId \
    --game_dir "$game_dir" --game_name "$game_name" \
    --nruns $nruns --verbose \
    --emb_type "$lm" \
    --no_train_episodes $neps --batch_size $batch_size \
    --max_train_steps $max_steps \
    --difficulty_level ${diff_level} \
    --default_pooling $pooling \
    --egreedy_epsilon $egreedyEpsilon --seed $seed \
    --eval_frequency $evalFrequency \
    --scorer_type $scorerType \
    --explore_only &

${scheduler} -o logs/${lm}_${scorerType}_run${runId}_${diff_level}_exploit-only_output.txt  \
python language_aware_agent.py --runid $runId \
    --game_dir "$game_dir" --game_name "$game_name" \
    --nruns $nruns --verbose \
    --emb_type "$lm" \
    --no_train_episodes $neps --batch_size $batch_size \
    --max_train_steps $max_steps \
    --difficulty_level ${diff_level} \
    --default_pooling $pooling \
    --egreedy_epsilon $egreedyEpsilon --seed $seed \
    --eval_frequency $evalFrequency \
    --scorer_type $scorerType \
    --exploit_only
