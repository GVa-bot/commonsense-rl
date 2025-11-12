#!/bin/bash

# Usage: ./run_game_experiments.sh <lm> <runId> <nruns>

lm=$1
runid=13
epsilon=0
nruns=3

# script_path='scripts/local/run_lm_experiments_jericho.sh'
script_path='scripts/local/run_lm_experiments_jericho_train-lm.sh'

# Full list of games to run, some have already been done
# game_list=("balances.z5" "deephome.z5" "detective.z5" "dragon.z5" "enchanter.z3" "inhumane.z5" "library.z5" "ludicorp.z5" "omniquest.z5" "pentari.z5" "zork1.z5" "zork3.z5")

# Full list of games without Zork 1 (already ran that one)
game_list=("balances.z5" "deephome.z5" "detective.z5" "dragon.z5" "enchanter.z3" "inhumane.z5" "library.z5" "ludicorp.z5" "omniquest.z5" "pentari.z5" "zork3.z5")


# List of games to run
# game_list=("balances.z5" "deephome.z5" "dragon.z5" "inhumane.z5" "library.z5" "ludicorp.z5" "pentari.z5")

for game_name in "${game_list[@]}"
do
    echo " - Running $game_name with $lm"
    ${script_path} $lm $runid $epsilon $nruns $game_name
     
done
