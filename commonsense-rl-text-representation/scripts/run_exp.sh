#!/usr/bin/env bash

# ./run_exp.sh Name Project RuniD GAME Queue GAMETYPE
# Eg., ./run_exp.sh 'easy12' 'iqa-easy' 1 'cleanup' 'x86_24h' 'easy' '*.ulx'
name=$1
project=$2
mem_size="32g"
nruns=1
runId=$3
ngpucores="16+1" #"32+1"
neps=100
train_size=1
batch_size=$train_size
exp_type=$4
queue=$5
diff_level=$6
game_files=$7
world_type='self' #'self', 'khop','khop+prune','manual', self_plus
local_type='ground' #'self', 'ground'

scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"


echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Experiments on " $exp_type "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level

#${scheduler} -out logs/random_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name ${game_files} --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --emb_loc ./embeddings/ --word_emb_type glove  --agent_type random --difficulty_level ${diff_level}

#${scheduler} -out logs/simple_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name ${game_files} --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level}

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_${local_type}_${world_type}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name ${game_files} --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt   --difficulty_level ${diff_level} --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type ${world_type} --local_evolve_type ${local_type}

#${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local_${diff_level}_${local_type}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name ${game_files} --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type ${world_type} --local_evolve_type ${local_type}

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_${world_type}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name ${game_files} --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type ${world_type} --local_evolve_type ${local_type}
