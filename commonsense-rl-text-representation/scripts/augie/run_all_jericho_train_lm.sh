
# game_dir="./games/jericho"
# games=("adventureland.z5" "zork1.z5" "zork3.z5" "balances.z5" "enchanter.z3" "dragon.z5" "library.z5" "detective.z5" "pentari.z5" "planetfall.z3" "sherlock.z5")
games=("ludicorp.z5" "pentari.z5" "detective.z5" "library.z5" "dragon.z5" "omniquest.z5")
lms=("albert" "roberta" "minilm" "simple" "hash")

for g in ${games[@]};
do
    for lm in ${lms[@]};
    do
        # gamefile=$(basename $g)
        gamefile="$g"
        jobname="$lm-$gamefile"
        echo "Submitting job for job $jobname"
        sbatch --output "logs/$jobname-finetuned.log" --wait -J "$jobname" scripts/augie/run_jericho_train_lm.sh $lm $gamefile 
    done
done