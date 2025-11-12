#!/bin/bash -l
#SBATCH --job-name=text-rl 
#SBATCH --time=24:0:0
#SBATCH --account=comp_sci
#SBATCH --partition=gpu 
#SBATCH --nodes=1 # number of tasks (processes) per node 
#SBATCH --ntasks-per-node=8 
#SBATCH --mail-type=end 
#SBATCH --mail-user=mgouveag@villanova.edu 


# ./run_lm_experiments_no_tuning.sh <lm> <runId> <epsilon> <nruns> <evalFrequency> <scorerType> <no_train_episodes> 
#                                   <game_dir> <game_name> <training_size>

# Default is running the game on the IQA experience.

lm=$1
runId=${2:-1}  # second argument or defaults to 999
diff_levels=('medium')
name="$lm-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=${4:-5}
ngpucores="32+1" #"16+1"
neps=${7:-100}
batch_size=1
egreedyEpsilon=${3:-0}  # 3rd argument or defaults to 0.05
evalFrequency=${5:-10}
scorerType=${6:-'lm-encoder'}
pooling="mean"
seed=$runId
queue="x86_24h"
game_dir=${8:-'./games/iqa'}
game_name=${9:-'*.ulx'}
training_size=${10:-1}

source ~/anaconda3/etc/profile.d/conda.sh 
conda activate ~/projects/commonsense-rl/commonsense-env/

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level



for diff_level in "${diff_levels[@]}"
do
    name="$lm-$diff_level-$runId"
    echo "$name"
    scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"
    
    # ${scheduler} -out logs/${lm}_${scorerType}_run${runId}_${diff_level}_output.txt -r v100  \
    python -u language_aware_agent.py --runid $runId \
        --game_dir "$game_dir" --game_name "$game_name" \
        --nruns $nruns --verbose \
        --emb_type "$lm" \
        --no_train_episodes $neps --batch_size $batch_size \
        --difficulty_level ${diff_level} \
        --train_and_test \
        --default_pooling $pooling \
        --egreedy_epsilon $egreedyEpsilon --seed $seed \
        --eval_frequency $evalFrequency \
        --scorer_type $scorerType \
        --train_lm 2> stderr.log
done
