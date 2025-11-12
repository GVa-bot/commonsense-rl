#!/bin/bash -l
#SBATCH --time=36:0:0
#SBATCH --account=comp_sci
#SBATCH --partition=gpu 
#SBATCH --nodes=1 # number of tasks (processes) per node 
#SBATCH --ntasks-per-node=1
#SBATCH --mail-type=end 
#SBATCH --mail-user=mgouveag@villanova.edu 


lm=$1
runId=${5:-1}  # second argument or defaults to 1
diff_level='jericho'
name="$lm-$diff_level-$runId"
project="twc"
mem_size="32g"
nruns=${4:-2}
ngpucores="32+1" #"16+1"
neps=${7:-100}
batch_size=1
egreedyEpsilon=${3:-0}  # 3rd argument or defaults to 0.05
evalFrequency=10000
scorerType=${6:-'lm-encoder'}
pooling="mean"
seed=$runId
queue="x86_24h"
game_dir=${8:-'./games/jericho'}
game_name=${2:-'zork1.z5'}
training_size=${10:-1}
max_steps=100000

echo "Experiments on TWC Baselines"
echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

source ~/anaconda3/etc/profile.d/conda.sh 
conda activate ~/projects/commonsense-rl/commonsense-env/

name="$lm-fine_tuning-$game_name-$runId"
echo "$name"
# scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"
# scheduler="srun -t $time --gres=gpu:$gpus --mail-user=$mail_user --mail-type=$mail_type "


# ${scheduler} -o logs/${lm}_${game_name}_run_${runId}_output.txt  \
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
    --scorer_type $scorerType \
    --train_lm \
    --train_and_test \
    # --exploit_only \
    &> logs/"$name".log &