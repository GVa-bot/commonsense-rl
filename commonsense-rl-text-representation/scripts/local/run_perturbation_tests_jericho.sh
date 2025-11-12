#!/bin/bash

path='saved_models/emnlp/jericho'
perturbation=('none' 'paraphrasing' 'substitute')
num_episodes=5

game_dir="games/jericho"
game_name="auto"

for file in $path/*
do
    echo $file
    for pert in ${perturbation[@]}
    do
        echo $pert
        python perturbation_tests.py $file \
            --game_dir "$game_dir" \
            --game_name $game_name \
            --perturbation $pert \
            --no_eval_episodes $num_episodes \
            --verbose \
            &> logs/perturbations-"$game_name".log
            
    done
    # RUN POS SIMP
    echo "pos_simp" 
    python perturbation_tests.py "$file" \
        --game_dir "$game_dir" \
        --game_name $game_name \
        --perturbation none \
        --no_eval_episodes $num_episodes \
        --verbose \
        --simp_pos \
        &> logs/perturbations-"$game_name".log
    
    # RUN SHUFFLE
    echo "shuffle_obs"
    python perturbation_tests.py "$file" \
        --game_dir "$game_dir" \
        --game_name $game_name \
        --perturbation none \
        --no_eval_episodes $num_episodes \
        --verbose \
        --shuffle_obs \
        &> logs/perturbations-"$game_name".log
done
