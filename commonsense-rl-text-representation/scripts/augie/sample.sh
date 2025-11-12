#!/bin/bash 
#SBATCH --job-name=text-rl 
#SBATCH --time=24:0:0
#SBATCH --account=me 
#SBATCH --qos=normal
#SBATCH --partition=shared 
#SBATCH --nodes=1 # number of tasks (processes) per node 
#SBATCH --ntasks-per-node=8 
#SBATCH --mail-type=end 
#SBATCH --mail-user=mgouveag@villanova.edu 
#SBATCH --gres=gpu:1


#### load and unload modules you may need 
# module load python/3.8

#### execute code
python hello_Augie.py

echo "Finished with job $SLURM_JOBID" 
