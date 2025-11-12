#!/usr/bin/env bash

# ./run_exp_zhc2.sh Name Project RuniD GAME GAMETYPE
# Eg., ./run_exp.sh 'easy12' 'iqa-easy' 1 'cleanup' 'easy'
name=$1
project=$2
runId=$3
exp_type=$4
diff_level=$5
queue="prod.long"
w_time="24:00"
nruns=1
neps=100
train_size=10
batch_size=${train_size}
resources="-R select[ngpus>0] -R rusage[ngpus_excl_p=1]"
activation="/u/atz/load_modules.sh"

scheduler="bsub -J $name -q $queue -W $w_time $resources"

mkdir -p logs
echo "Run Id:" ${runId} "Queue" ${queue}
echo "Experiments on " ${exp_type} "Num Runs:" ${nruns}   "Num Train episodes:" ${neps}  "Difficulty " ${diff_level}

job="$activation; python -u train_agent.py --runid $runId --game_dir ./games/$exp_type --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --emb_loc ./embeddings/ --word_emb_type glove  --agent_type random --difficulty_level $diff_level"
echo ${job} | ${scheduler} -o logs/random_${exp_type}_run${runId}_glove_${diff_level}_output.txt

job="$activation; python -u train_agent.py --runid $runId --game_dir ./games/$exp_type --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level $diff_level"
echo ${job} | ${scheduler} -o logs/simple_${exp_type}_run${runId}_glove_${diff_level}_output.txt

job="$activation; python -u train_agent.py --runid $runId --game_dir ./games/$exp_type --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt   --difficulty_level $diff_level --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type khop+prune --local_evolve_type self"
echo ${job} | ${scheduler} -o logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_output.txt

job="$activation; python -u train_agent.py --runid $runId --game_dir ./games/$exp_type --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level $diff_level --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type khop+prune --local_evolve_type self"
echo ${job} | ${scheduler} -o logs/kg_${exp_type}_run${runId}_glove_evolve_local_${diff_level}_output.txt

job="$activation; python -u train_agent.py --runid $runId --game_dir ./games/$exp_type --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level $diff_level --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/ --world_evolve_type khop+prune --local_evolve_type self"
echo ${job} | ${scheduler} -o logs/kg_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_output.txt