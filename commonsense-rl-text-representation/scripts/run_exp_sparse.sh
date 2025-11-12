#!/usr/bin/env bash

project="acl_sparse_coattn"
mem_size="32g"
queue="x86_24h" #"x86_7d"
ngpucores="4+1" #"16+1"
scheduler="jbsub -proj $project -queue $queue -cores $ngpucores -mem $mem_size"

echo "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
result_dir="/dccstor/keerti1/research/csrl_results/test_sparsecoattn"
neps=100
nruns=1
batch_size=1
exp_type="cleanup"
header="acl_sparse_coattn" # twc
#declare -a diff_levels=("easy" "medium" "hard")
declare -a diff_levels=("easy" "medium" "newmedium")
#declare -a rundIds=(1 2 3 4 5)
declare -a rundIds=(1 2 3 4 5)
#declare -a rundIds=(6 7 8 9 10)

word_emb_type="numberbatch"
comb_type="coattn"

for diff_level in "${diff_levels[@]}"
do

#    # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type coattn
#    for runId in "${rundIds[@]}"
#    do
#    ${scheduler} -name "clw-coattn-self-self-${diff_level}-${runId}"  -out logs/${header}_kg_coattn_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_self_output.txt \
#        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --comb_type ${comb_type}\
#        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
#        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
#        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
#        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
#        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
#    done

        # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type Sparse coattn
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "sparse-coattn-${diff_level}-${runId}"  -out logs/${header}_kg_sparse_coattn_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_self_self_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --comb_type ${comb_type} --attention_type sparse\
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  \
        --no_train_episodes ${neps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done

done
