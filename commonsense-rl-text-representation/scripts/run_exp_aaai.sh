#!/usr/bin/env bash

# Usage  ./run_exp.sh
name="aaaiexp"
project="iqa"
mem_size="16g"
queue="x86_24h"
ngpucores="2+1" #"16+1"
scheduler="jbsub -proj $project -name $name -queue $queue -cores $ngpucores -mem $mem_size"


echo "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
#echo "Experiments on " $exp_type "Num Runs:" $nruns   "Num Train episodes:" $neps  "Difficulty " $diff_level
#traineps=100 and #evalepisodes=100, and train_max_step=50 and test_max_step=50
neps=100
nruns=1
train_size=1
batch_size=1
exp_type="iqa" # Using the IQA game folder, not the "Cleanup" folder
#declare -a diff_levels=("easy" "medium" "hard")
declare -a diff_levels=("easy")
declare -a rundIds=( 1 2 3 4 5) #Easy Difficulty 10 runs (to account for the variance)
#declare -a rundIds=( 1 2 3)


#for runId in ${rundIds[@]}; do echo `expr $runId + 1`; done

#### EASY Experiments on IQA Game folder ####
for diff_level in "${diff_levels[@]}"
do
    # Random Agent
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/random_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type random --difficulty_level ${diff_level}
#    done

    ##### ---------------------------- ####
    ##### TEXT #### Setting
    ##### ---------------------------- ####
    # Simple Glove Agent - LSTM-A2C
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/simple_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level}
#    done
#
    # Simple Numberbatch Agent
    for runId in ${rundIds[@]}
    do
    ${scheduler} -out logs/simple_${exp_type}_run${runId}_numberbatch_${diff_level}_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level}
    done

    # DRRN text-based simple Glove Agent
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/drrn_${exp_type}_run${runId}_glove_${diff_level}_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level} --action_score_type relevance
#    done
#
#    # DRRN text-based simple Numberbatch Agent
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/drrn_${exp_type}_run${runId}_numberbatch_${diff_level}_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0  --agent_type simple --difficulty_level ${diff_level} --action_score_type relevance
#    done

#    ##### ---------------------------- ####
#    ##### WORLD #### Setting
#    ##### ---------------------------- ####
#    # Commonsense Contextual Subgraph only
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kgonly_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus --graph_only
#    done
#
#    # Commonsense Manual Subgraph only
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kgonly_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_manual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual --graph_only
#    done
#
#    ##### ---------------------------- ####
#    ##### TEXT + LOCAL #### Setting
#    ##### ---------------------------- ####
#    # KG Glove + Self-generated Local Subgraph KG-A2C
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local_${diff_level}_self_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type glove --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done
#
#    # KG Glove + Ground Local Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local_${diff_level}_self_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve --graph_emb_type glove --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done
#
#    ##### ---------------------------- ####
#    ##### TEXT + WORLD #### Setting
#    ##### ---------------------------- ####
#    # KG Glove + Commonsense Contextual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus
#    done
#
#    # KG Glove + Commonsense Manual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_world_${diff_level}_manual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual
#    done
#
#
    # KG Numberbatch + Commonsense Contextual Subgraph
    for runId in ${rundIds[@]}
    do
    ${scheduler} -out logs/kg_${exp_type}_run${runId}_numberbatch_evolve_world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus
    done

    #KG Numberbatch + Commonsense Manual Subgraph
    for runId in ${rundIds[@]}
    do
    ${scheduler} -out logs/kg_${exp_type}_run${runId}_numberbatch_evolve_world_${diff_level}_manual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual
    done

    ##### ---------------------------- ####
    ##### TEXT + LOCAL + WORLD #### Setting
    ##### ---------------------------- ####
    # KG Glove + Local ground subgraph + Commonsense Contextual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done
#
#    # KG Glove + Local ground subgraph + Commonsense Manual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type glove --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done
#
#    # KG Numberbatch + Local ground subgraph + Commonsense Contextual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done
#
#    # KG Numberbatch + Local ground subgraph + Commonsense Contextual Subgraph
#    for runId in ${rundIds[@]}
#    do
#    ${scheduler} -out logs/kg_${exp_type}_run${runId}_glove_evolve_local+world_${diff_level}_contextual_output.txt  python -u train_agent.py --results_dir /dccstor/keerti1/research/csrl_results/aaai --runid $runId --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done

done
