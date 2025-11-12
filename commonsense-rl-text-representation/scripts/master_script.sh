#!/usr/bin/env bash

# ./run_exp.sh Name Project RunD GAME Queue GAMETYPE
# Eg., ./run_exp.sh 'hard12' 'iqa-hard' 2 'cleanup' 'x86_24h' 'hard'
name=$1
project=$2
mem_size="32g"
nruns=1
runId=$3
ngpucores="16+1"
neps=200
train_size=1
batch_size=$train_size
exp_type=$4
queue=$5
diff_level=$6
scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"


echo "Run Id:" $runId "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
echo "Experiments on " $exp_type "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level


# cleanup games
if [[ $exp_type = "cleanup" ]]
then
${scheduler} -out logs/random_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --emb_loc ./embeddings/ --word_emb_type glove  --agent_type random --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/simple_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_full_local+world_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_full_local_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_full_world_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt   --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --training_size 0

${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --training_size 0


# GATA Experiments
else
${scheduler} -out logs/random_gata_run${runId}_train${train_size}_diff${diff_level}_glove_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --emb_loc ./embeddings/ --word_emb_type glove --agent_type random --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/simple_gata_run${runId}_train${train_size}_diff${diff_level}_glove_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_full_local+world_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt   --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_full_local_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt  --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_full_world_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode full --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt  --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_evolve_local+world_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt    --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_evolve_local_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt  --difficulty_level $diff_level --training_size $train_size

${scheduler} -out logs/kg_gata_run${runId}_train${train_size}_diff${diff_level}_glove_evolve_world_output.txt  python -u train_agent.py --runid $runId --game_dir ./games/gata --game_name *.z8 --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt  --difficulty_level $diff_level --training_size $train_size
fi