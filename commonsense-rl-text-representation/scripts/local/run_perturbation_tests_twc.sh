#!/bin/bash

path='saved_models/twc/roberta'
# perturbation=('none' 'paraphrasing' 'substitute')
perturbation=("none" "substitute")
num_episodes=3

input_lm=$1

# # path_ft="saved_models/twc/albert/albert+lm-encoder+fine_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_1_runId_50_steps_0.90gamma_0.0001lr(4).pt"
# path_ft="saved_models/twc/roberta/roberta+lm-encoder+fine_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_1_runId_50_steps_0.90gamma_0.0001lr(4).pt"
# for pert in ${perturbation[@]}
# do
#     echo $pert
#     python perturbation_tests.py $path_ft \
#         --game_name *.ulx \
#         --perturbation $pert \
#         --no_eval_episodes $num_episodes \
#         --verbose \
#         --input_lm \
#         &> logs/perturbations-twc-"$pert".log
# done

# path_fixed="saved_models/twc/albert/albert+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_999_runId_50_steps_0.90gamma_0.0001lr(4).pt"
# path_fixed="saved_models/twc/roberta/roberta+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_999_runId_50_steps_0.90gamma_0.0001lr(4).pt"
path_fixed="saved_models/hash+lm-encoder+no_tuning_iqa_5_runs_100_episodes_3_hsize_0.00_eps_medium_999_runId_50_steps_0.90gamma_0.0001lr_best.pt"
for pert in ${perturbation[@]}
do
    echo $pert
    python perturbation_tests.py $path_fixed \
        --game_name *.ulx \
        --perturbation $pert \
        --no_eval_episodes $num_episodes \
        --verbose \
        &> logs/perturbations-twc-"$pert".log
done



# for file in $path/*
# do
#     echo $file
#     for pert in ${perturbation[@]}
#     do
#         echo $pert
#         python perturbation_tests.py $file \
#             --game_name *.ulx \
#             --perturbation $pert \
#             --no_eval_episodes $num_episodes \
#             --verbose \
#             &> logs/perturbations-twc.log
#     done
# done