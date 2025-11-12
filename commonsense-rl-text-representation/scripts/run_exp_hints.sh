#!/usr/bin/env bash

project="twc-hints"
mem_size="16g"
queue="x86_24h" #"x86_7d"
ngpucores="4+1" #"16+1"
scheduler="jbsub -proj $project -queue $queue -cores $ngpucores -mem $mem_size"

echo "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
result_dir="/dccstor/keerti1/research/csrl_results/ijcai_ftwp"
neps=5
max_step_per_episode=100
nruns=1
train_size=1
batch_size=1
exp_type="ftwp"
header="ftwp" # twc
#declare -a diff_levels=("easy" "medium" "hard")
declare -a diff_levels=("cooking")
#declare -a rundIds=(1 2 3 4 5)
declare -a rundIds=(1 2 3)
#declare -a rundIds=(6 7 8 9 10)

enable_manual_world_eval=false
enable_manual_local_eval=true
word_emb_type="glove"


for diff_level in "${diff_levels[@]}"
do
    ##### ---------------------------- ####
    ##### Random
    ##### ---------------------------- ####
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "random-${diff_level}-${runId}" -out logs/${header}_random_${exp_type}_run${runId}_${diff_level}_output.txt  \
    python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
    --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns --train_max_step_per_episode ${max_step_per_episode}  \
    --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ \
    --word_emb_type glove --egreedy_epsilon 0.0  --agent_type random --difficulty_level ${diff_level}
    done

    ##### ---------------------------- ####
    ##### TEXT Only
    ##### ---------------------------- ####
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "simple-${diff_level}-${runId}" -out logs/${header}_simple_${exp_type}_run${runId}_numberbatch_${diff_level}_self_output.txt  \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type simple --difficulty_level ${diff_level}
    done

    ##### ---------------------------- ####
    ##### DRRN
    ##### ---------------------------- ####
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "drrn-${diff_level}-${runId}" -out logs/${header}_drrn_${exp_type}_run${runId}_numberbatch_${diff_level}_self_output.txt  \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type numberbatch --egreedy_epsilon 0.0 --agent_type simple --difficulty_level ${diff_level} --action_score_type relevance
    done

    ##### ---------------------------- ####
    ##### TEXT + LOCAL
    ##### ---------------------------- ####
    # KG Numberbatch + Self-generated Local Subgraph [KG-A2C]
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "loc-self-${diff_level}-${runId}" -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_local_${diff_level}_self_output.txt  \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve \
        --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --local_evolve_type self \
        --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done

    # KG Numberbatch + Ground Local Subgraph
    if [ ${enable_manual_local_eval} != false ]; then
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "loc-ground-${diff_level}-${runId}" -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_local_${diff_level}_ground_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local --graph_mode evolve \
        --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --local_evolve_type ground \
        --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
    fi

    ##### ---------------------------- ####
    ##### TEXT + WORLD
    ##### ---------------------------- ####
    # KG Numberbatch + Commonsense Contextual Subgraph
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "world-self-${diff_level}-${runId}"  -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_world_${diff_level}_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type self_plus
    done

    # KG Numberbatch + Commonsense Manual Subgraph
    if [ ${enable_manual_world_eval} != false ]; then
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "world-manual-${diff_level}-${runId}" -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_world_${diff_level}_manual_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  \
        --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} --world_evolve_type manual
    done
    fi

    ##### ---------------------------- ####
    ##### TEXT + LOCAL + WORLD
    ##### ---------------------------- ####
    # KG Numberbatch + Local ground subgraph + Commonsense Contextual Subgraph
    if [ ${enable_manual_local_eval} != false ]; then
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-ground-self-${diff_level}-${runId}"  -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_ground_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
    fi

    # KG Numberbatch + Local ground subgraph + Commonsense Manual Subgraph
    if [ ${enable_manual_world_eval} != false ] && [ ${enable_manual_local_eval} != false ]; then
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-ground-manual-${diff_level}-${runId}" -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_ground_manual_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  \
        --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type manual --local_evolve_type ground --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
    fi

    # KG Numberbatch + Local self subgraph + Commonsense Manual Subgraph
    if [ ${enable_manual_world_eval} != false ]; then
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-self-manual-${diff_level}-${runId}" -out logs/${header}_kg_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_manual_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} \
        --initial_seed $runId --game_dir ./games/${exp_type} --game_name *.ulx --nruns $nruns  \
        --no_train_episodes $neps --batch_size $batch_size --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type manual --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
    fi

    # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type indep
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-indep-self-self-${diff_level}-${runId}"  -out logs/${header}_kg_indep_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} --comb_type indep\
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done


    # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type merge
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-merge-self-self-${diff_level}-${runId}"  -out logs/${header}_kg_merge_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} --comb_type merge\
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done

    # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type coattn
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "clw-coattn-self-self-${diff_level}-${runId}"  -out logs/${header}_kg_coattn_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --train_max_step_per_episode ${max_step_per_episode}  --eval_max_step_per_episode ${max_step_per_episode} --comb_type coattn\
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
done
