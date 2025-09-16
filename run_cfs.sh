#!/bin/bash  --login 
        
#SBATCH --job-name=run_cfs
#SBATCH --time=2:00:00
#SBATCH --nodes=1
#SBATCH --partition=short
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=36
#SBATCH --account=evix
#SBATCH --priority=TOP
#SBATCH --mem=240G
#SBATCH --qos=high
#SBATCH--mail-type=FAIL
#SBATCH --mail-user=tjonas@nrel.gov
#SBATCH -o X_%j_%u_%x_.out
        
module load anaconda3
conda activate cfs
python run.py