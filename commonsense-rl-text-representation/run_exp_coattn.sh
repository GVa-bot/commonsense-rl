#!/usr/bin/env bash

project="acl_coattn"
mem_size="32g" #64g
queue="x86_24h" #"x86_7d"
ngpucores="4+1" #"16+1"
scheduler="jbsub -proj $project -queue $queue -require k80 -cores $ngpucores -mem $mem_size"

echo "Queue" $queue "Total Mem:" $mem_size "Num CPU+GPU:" $ngpucores
result_dir="/dccstor/keerti1/research/csrl_results/test_sparsecoattn"
neps=100
nsteps=50
nruns=1
batch_size=1
exp_type="cleanup"
header="acl_coattn" # twc
declare -a diff_levels=("easy" "newmedium" "medium")
declare -a rundIds=(1 2 3 4 5)

word_emb_type="numberbatch"
comb_type="coattn"
attn_type="simple" #sparse

#declare -a comb_types=("indep" "coattn")
#declare -a comb_types=("merge") # needs 64g mem_size
#comb_type="merge" # indep, merge

for diff_level in "${diff_levels[@]}"
do
#  for comb_type in "${comb_types[@]}"
#  do
    # KG Numberbatch + Local self subgraph + Commonsense Contextual Subgraph + comb_type
    for runId in "${rundIds[@]}"
    do
    ${scheduler} -name "${comb_type}-${diff_level}-${runId}"  -out logs/${header}_kg_${comb_type}_${exp_type}_run${runId}_numberbatch_evolve_local+world_${diff_level}_output.txt \
        python -u train_agent.py --results_dir ${result_dir} --runid ${runId} --comb_type ${comb_type} --attention_type ${attn_type}\
        --initial_seed ${runId} --game_dir ./games/${exp_type} --game_name *.ulx --nruns ${nruns}  --train_max_step_per_episode ${nsteps}\
        --no_train_episodes ${neps} --eval_max_step_per_episode ${nsteps} --batch_size ${batch_size} --hist_scmds_size 3 --emb_loc ./embeddings/ \
        --word_emb_type ${word_emb_type} --egreedy_epsilon 0.0 --agent_type knowledgeaware --graph_type local+world \
        --graph_mode evolve --graph_emb_type numberbatch --kg_loc kg/conceptnet/kg.txt --difficulty_level ${diff_level} \
        --world_evolve_type self_plus --local_evolve_type self --corenlp_url http://iqa962.sl.cloud9.ibm.com:9000/
    done
#  done
done
