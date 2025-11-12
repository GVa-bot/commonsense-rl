#!/bin/bash -l

#SBATCH --job-name=python_test_gpu
#SBATCH --time=00:05:00
#SBATCH --account=comp_sci
#SBATCH --partition=gpu                                                          
#SBATCH --nodes=1
#SBATCH --mail-type=end
#SBATCH --mail-user=mgouveag@villanova.edu 

source ~/anaconda3/etc/profile.d/conda.sh 
conda activate ~/projects/commonsense-rl/commonsense-env/

python utils/test_torch_cuda.py